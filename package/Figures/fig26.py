"""Rebuild the two electrical reference points from finite windows and Figure 26.

Run python fig26.py with the numerical inputs supplied. Requires Python 3.10+,
reportlab, Pillow, pypdfium2, and regular and bold Arial or Liberation Sans.
The two input CSVs contain scan-level ALK averages at each set point and five PEM
segment summaries, without individual record times. Empty fields indicate
an inapplicable or unavailable measurement.

For ALK, average the two measured voltages and the two mean currents at
each set point. Fit current on measured voltage by ordinary least squares
using the 16 paired means at settings from 1.70 through 2.00 V. Invert
this fitted relation for the voltage-versus-current plot. The least-squares
residuals are in current. The slope is an apparent slope over the selected range.

For PEM, weight all five segments equally for both current and voltage.
The alternative record-weighted current is a sensitivity check only. For
both devices, reference power is the product of the two measured means
before rounding. It is not the mean of individual voltage-current products.
No dynamic response or gas measurements enter the figure.
"""
from pathlib import Path
import os
import csv
import statistics as stats
from io import BytesIO
import pypdfium2 as pdfium
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas


from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
OUT = OUTPUT
scans = [sorted((float(r['set_voltage_V']), float(r['mean_voltage_V']),
                 float(r['mean_current_A'])) for r in read_table(INPUTS,'alk_scans.csv')
                if int(r['scan'])==k) for k in (1,2)]
segments = sorted((int(r['segment']), int(r['records']),float(r['mean_voltage_V']),
                   float(r['mean_current_A']),float(r['min_current_A']),float(r['max_current_A']))
                  for r in read_table(INPUTS,'pem_segments.csv'))
assert all(len(scan)==26 for scan in scans)
assert [s[1] for s in segments] == [140, 25, 25, 25, 25]
for s in scans:
    assert [round(t[0] * 100) for t in s] == list(range(150, 201, 2))

means = [(u[0], (u[1] + v[1]) / 2, (u[2] + v[2]) / 2)
         for u, v in zip(*scans)]
relative = [100 * abs(u[2] - v[2]) / u[2] for u, v in zip(*scans)]
fit = [(v, i) for setting, v, i in means if setting >= 1.70]
voltage, current = zip(*fit)
assert len(fit) == 16 and min(current) * 1000 / 15 >= 23
gain, offset = stats.linear_regression(voltage, current)
slope, intercept = 1 / gain, -offset / gain
r2 = stats.correlation(voltage, current) ** 2
_, alk_v, alk_i = means[-1]
alk_j = alk_i * 1000 / 15
alk_p = alk_v * alk_i
pem_v = stats.mean(s[2] for s in segments)
pem_i = stats.mean(s[3] for s in segments)
pem_p = pem_i * pem_v
sd = stats.stdev(s[3] for s in segments)
cv = 100 * sd / pem_i
record_mean = sum(s[1] * s[3] for s in segments) / sum(s[1] for s in segments)
assert round(alk_p, 4) == 6.6384 and round(pem_p, 4) == 30.8454
assert (round(intercept, 3), round(slope, 3), round(r2, 3)) == (1.684, 0.100, 0.991)
print(f'ALK relative current difference vs scan 1, mean, median, max (%): '
      f'{stats.mean(relative):.4f}, {stats.median(relative):.4f}, {max(relative):.4f}')
print(f'ALK fit I = {gain:.8f} V + ({offset:.8f})')
print(f'ALK inverse V = {intercept:.8f} + {slope:.8f} I, R squared = {r2:.8f}')
print(f'ALK: {alk_v:.8f} V, {alk_i:.8f} A, {alk_j:.4f} mA/cm2, {alk_p:.8f} W')
print(f'PEM: {pem_v:.8f} V, {pem_i:.8f} A, {pem_p:.8f} W')
print(f'PEM sample SD = {sd:.8f} A, CV = {cv:.5f}%, all records = {record_mean:.8f} A')


W, H = 445, 219
INK, GRAY, GRID, WHITE = '#152F42', '#405B6C', '#C8D6DD', '#FFFFFF'
BLUE, TEAL, RED = '#184F79', '#007976', '#AA481F'
PALE, MINT = '#E6F0F8', '#E6F4F1'
buf = BytesIO()
c = canvas.Canvas(buf, pagesize=(W, H), invariant=1)
boxes = []


def label(x, y, s, size=8.4, color=INK, face='R', align='center'):
    width = pdfmetrics.stringWidth(s, face, size)
    left = x - width * {'left': 0, 'center': .5, 'right': 1}[align]
    right, top, bottom = left + width, y - .8 * size, y + .25 * size
    assert size >= 8.1 and 0 < left < right < W and 0 < top < bottom < H, (s, left, right)
    for l, t, r, b, title in boxes:
        assert right <= l or r <= left or bottom <= t or b <= top, (s, title)
    boxes.append((left, top, right, bottom, s))
    c.setFont(face, size)
    c.setFillColor(HexColor(color))
    c.drawString(left, H - y, s)


def line(x, y, xx, yy, color=GRID, width=.5, dash=()):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.setDash(dash)
    c.line(x, H - y, xx, H - yy)
    c.setDash()


def band(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - h, w, h, stroke=0, fill=1)


def mark(x, y, style, radius):
    c.setLineWidth(.8)
    if style == 'square':
        c.setStrokeColor(HexColor(RED))
        c.setFillColor(HexColor(WHITE))
        c.rect(x - radius, H - y - radius, 2 * radius, 2 * radius, stroke=1, fill=1)
    else:
        c.setStrokeColor(HexColor(WHITE))
        c.setFillColor(HexColor(BLUE if style == 'circle' else TEAL))
        c.circle(x, H - y, radius, stroke=int(style == 'mean'), fill=1)


# The two scans retain their original data coordinates, with no jitter.
label(2, 10, '(a) ALK cell polarization', 10, INK, 'B', 'left')
label(2, 23, 'Two scans at 26 set points from 1.50 to 2.00 V', 8.45, GRAY, 'R', 'left')
label(228, 10, '(b) PEM stack at a 3.50 V set point', 10, INK, 'B', 'left')
label(228, 23, 'Five segments with 240 current readings in total', 8.45, GRAY, 'R', 'left')
line(222, 4, 222, 179)
mark(10, 36, 'circle', 2.15)
label(17, 39, 'Scan 1', 8.5, BLUE, 'B', 'left')
mark(65, 36, 'square', 1.95)
label(72, 39, 'Scan 2', 8.5, RED, 'B', 'left')
line(118, 36, 134, 36, INK, .95, [3, 1.7])
label(138, 39, 'Fit to 16 means', 8.5, INK, 'R', 'left')

top, base = 48, 150
def xa(amp):
    return 34 + (amp + .065) * 176 / 3.565


def ya(measured_v):
    return base - (measured_v - 1.48) * (base - top) / .55


for index in range(8):
    val = index / 2
    x = xa(val)
    line(x, top, x, base)
    line(x, base, x, base + 2.7, GRAY)
    label(x, 162, f'{val:g}', 8.2)
for index in range(15, 21):
    val = index / 10
    y = ya(val)
    line(34, y, 210, y)
    label(30, y + 2.75, f'{val:.1f}', 8.2, INK, 'R', 'right')
line(34, top, 34, base, GRAY, .7)
line(34, base, 210, base, GRAY, .7)
c.saveState()
c.translate(8, H - (base + top) / 2)
c.rotate(90)
c.setFillColor(HexColor(INK))
c.setFont('R', 8.45)
c.drawCentredString(0, 0, 'Measured voltage (V)')
c.restoreState()
label(121, 176, 'Cell current, I (A)', 8.65)
for scan, col, style in zip(scans, [BLUE, RED], ['circle', 'square']):
    pts = [(xa(i), ya(v)) for _, v, i in scan]
    for start, end in zip(pts, pts[1:]):
        line(*start, *end, col, .82)
    for xx, yy in pts:
        mark(xx, yy, style, 1.42 if style == 'circle' else 1.13)
line(xa(min(current)), ya(intercept + min(current) * slope),
     xa(max(current)), ya(intercept + max(current) * slope), INK, .93, [2.8, 1.7])
band(108, 115, 99, 30, WHITE)
label(158, 126, f'V = {intercept:.3f} + {slope:.3f} I', 8.7, INK, 'B')
label(158, 139, f'R² = {r2:.3f}', 8.45, GRAY)

# Put all segment means in a dedicated column to keep labels off the bars.
label(240, 39, 'Seg.', 8.35, INK, 'B')
label(266, 39, 'n', 8.35, INK, 'B')
label(343, 39, 'Min to max and mean', 8.35, INK, 'B')
label(426, 39, 'Mean (A)', 8.15, INK, 'B')
left, right = 282, 404


def xb(i):
    return left + (i - 8.4) * (right - left) / 1.2


for n in range(5):
    if n % 2 == 0:
        band(228, top + n * (base - top) / 5, 216, (base - top) / 5, '#F3F7F8')
for tick in [8.4, 8.7, 9.0, 9.3, 9.6]:
    x = xb(tick)
    line(x, top, x, base)
    line(x, base, x, base + 2.7, GRAY)
    label(x, 162, f'{tick:.1f}', 8.2)
line(left, base, right, base, GRAY, .7)
label(343, 176, 'Stack current (A)', 8.65)
for idx, n, v, mean, lo, hi in segments:
    y = top + (idx - .5) * (base - top) / 5
    label(240, y + 2.9, f'S{idx}', 8.5)
    label(266, y + 2.9, str(n), 8.5)
    label(426, y + 2.9, f'{mean:.3f}', 8.5, TEAL, 'B')
    line(xb(lo), y, xb(hi), y, TEAL, 1.08)
    for end in (lo, hi):
        line(xb(end), y - 3.5, xb(end), y + 3.5, TEAL, .85)
    mark(xb(mean), y, 'mean', 2.95)

# The powers use the measured mean voltages, not their nominal set points.
band(1, 184, 216, 34, PALE)
band(228, 184, 216, 34, MINT)
label(109, 197, f'Means at the 2.00 V setting     {alk_v:.3f} V and {alk_i:.3f} A', 8.4)
label(109, 211, f'ALK reference power     {alk_p:.4f} W', 9.0, BLUE, 'B')
label(336, 197, f'Equal segment weights     {pem_v:.3f} V and {pem_i:.3f} A', 8.4)
label(336, 211, f'PEM reference power     {pem_p:.4f} W', 9.0, TEAL, 'B')
c.showPage()
c.save()
doc = pdfium.PdfDocument(buf.getvalue())
for dpi, suffix in [(600, '')]:
    image = doc[0].render(scale=dpi / 72).to_pil()
    image.save(OUT / f'fig26{suffix}.png', dpi=(dpi, dpi))
doc.close()
