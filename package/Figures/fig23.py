"""Draw Figure 23 using only the study values in fig23_data.csv.

Run python fig23.py with Python 3.9+, reportlab, pypdfium2 and Pillow.
Fonts: Arial or Liberation Sans, regular and bold. The script writes a
600 dpi PNG in the shared output directory.

Source: Tran et al., Energy Conversion and Management 357 (2026), 121416.
https://doi.org/10.1016/j.enconman.2026.121416
Table 2 gives the number of stacks and balance-of-plant (BOP) skids.
Section 3.3 reports the simulated reductions in cumulative BOP energy
relative to duplication, and the text accompanying Fig. 7b gives kWh.
Table 5 gives the specific energy of the whole system in kWh/kg H2.

The two architectures at each capacity use the same seven-day wind and
PV profile. The reported savings apply only to BOP energy. They are not
calculated from the separate rounded BOP-specific energy column. The
simulation cannot quantify the peak capacity margin or failure risk.
"""
import csv
from io import BytesIO
import os
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
import pypdfium2 as pdfium

from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
OUT = OUTPUT
with (SOURCE_DIR / 'fig23_data.csv').open(encoding='utf-8-sig', newline='') as fh:
    rows = list(csv.DictReader(fh))
assert [int(row['capacity_MW']) for row in rows] == [10, 100]
for row in rows:
    assert row['source_doi'] == '10.1016/j.enconman.2026.121416'
    assert int(row['profile_hours']) == 168
    assert int(row['stacks']) == int(row['duplicated_BOP_skids'])
    assert int(row['stacks']) * 1.25 == int(row['capacity_MW'])
    reference = float(row['duplicated_BOP_energy_kWh'])
    shared = float(row['shared_BOP_energy_kWh'])
    # Check the precision of the reported percentages without replacing them.
    assert round(100 * (reference - shared) / reference) == int(row['reported_BOP_energy_saving_percent'])


W, H = 445, 157  # print points
INK, GRAY, GRID = '#192F40', '#546778', '#C9D7DD'
TEAL, BLUE, STRIPE, WHITE = '#007C78', '#194E79', '#F3F7F8', '#FFFFFF'
buf = BytesIO()
c = canvas.Canvas(buf, pagesize=(W, H), invariant=1)
label_boxes = []


def text(x, y, label, size=8.6, color=INK, face='R', anchor='center'):
    width = pdfmetrics.stringWidth(label, face, size)
    left = x - width * {'left': 0, 'center': .5, 'right': 1}[anchor]
    right = left + width
    top, bottom = y - size * .79, y + size * .23
    assert left > 0 and right < W and top > 0 and bottom < H, (label, left, right)
    for l, r, t, b, s in label_boxes:
        assert right <= l or left >= r or top >= b or bottom <= t, (s, label)
    label_boxes.append((left, right, top, bottom, label))
    c.setFont(face, size)
    c.setFillColor(HexColor(color))
    c.drawString(left, H - y, label)


def line(x, y, xx, yy, color=GRID, weight=.55):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    c.line(x, H - y, xx, H - yy)


def rect(x, y, width, height, color):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - height, width, height, stroke=0, fill=1)


def marker(x, y, shared):
    c.setLineWidth(1.25)
    if shared:
        c.setFillColor(HexColor(TEAL))
        c.circle(x, H - y, 3.55, stroke=0, fill=1)
    else:
        c.setFillColor(HexColor(WHITE))
        c.setStrokeColor(HexColor(BLUE))
        c.rect(x - 3, H - y - 3, 6, 6, stroke=1, fill=1)


# Both panels share the same two capacity rows. Bars have a true zero.
# The dot plot uses a labeled, expanded horizontal scale for system energy.
left_a, right_a = 78, 230
left_b, right_b = 264, 430


def pos_a(percent):
    assert 0 <= percent <= 40
    return left_a + (right_a - left_a) * percent / 40


def pos_b(kwh_per_kg):
    assert 52.0 <= kwh_per_kg <= 54.5
    return left_b + (right_b - left_b) * (kwh_per_kg - 52.0) / 2.5


text(4, 11, 'PEM plant', 9.7, INK, 'B', 'left')
text(4, 25, 'BOP skids', 8.6, GRAY, 'R', 'left')
text(154, 11, '(a) Auxiliary energy saved', 9.7, INK, 'B')
text(154, 25, 'Relative to duplicated BOP', 8.6, GRAY)
# Draw the subscript separately because some Arial files lack U+2082.
heading = [('(b) System energy use (kWh/kg H', 9.7, 11),
           ('2', 6.8, 13.2), (')', 9.7, 11)]
x = 347 - .5 * sum(pdfmetrics.stringWidth(s, 'B', sz) for s, sz, _ in heading) - .3
for label, sz, y in heading:
    text(x, y, label, sz, INK, 'B', 'left')
    x += pdfmetrics.stringWidth(label, 'B', sz) + .3
marker(279, 22.2, True)
text(287, 25, 'Shared BOP', 8.5, TEAL, 'B', 'left')
marker(352, 22.2, False)
text(360, 25, 'Duplicated BOP', 8.5, BLUE, 'B', 'left')
rect(1, 33, W - 2, 39, STRIPE)
line(1, 33, W - 1, 33, GRAY)
for tick in range(0, 41, 10):
    x = pos_a(tick)
    line(x, 33, x, 111)
    line(x, 111, x, 114, GRAY)
    text(x, 124, f'{tick}%', 8.3)
for tick in [52, 52.5, 53, 53.5, 54, 54.5]:
    x = pos_b(tick)
    line(x, 33, x, 111)
    line(x, 111, x, 114, GRAY)
    text(x, 124, f'{tick:.1f}', 8.3)
line(left_a, 33, left_a, 111, GRAY)
line(left_a, 111, right_a, 111, GRAY)
line(left_b, 111, right_b, 111, GRAY)
for row, y in zip(rows, [52.5, 91.5]):
    text(4, y - 2.5, row['capacity_MW'] + ' MW', 9.5, INK, 'B', 'left')
    text(4, y + 9.5, row['duplicated_BOP_skids'] + ' to ' + row['shared_BOP_skids'],
         8.6, GRAY, 'R', 'left')
    saving = int(row['reported_BOP_energy_saving_percent'])
    end = pos_a(saving)
    rect(left_a, y - 8, end - left_a, 16, TEAL)
    text(end - 5, y + 3.2, f'{saving}%', 9.3, WHITE, 'B', 'right')
    sec_s = float(row['shared_system_kWh_per_kg_H2'])
    sec_d = float(row['duplicated_system_kWh_per_kg_H2'])
    xs, xd = pos_b(sec_s), pos_b(sec_d)
    line(xs, y, xd, y, GRAY, 1.15)
    marker(xs, y, True)
    marker(xd, y, False)
    bg = STRIPE if y < 72 else WHITE
    rect(xs - 27.5, y - 6, 22, 12, bg)
    rect(xd + 5.5, y - 6, 22, 12, bg)
    text(xs - 7.3, y + 3.2, f'{sec_s:.1f}', 9.2, TEAL, 'B', 'right')
    text(xd + 7.3, y + 3.2, f'{sec_d:.1f}', 9.2, BLUE, 'B', 'left')
line(1, 133, W - 1, 133)
text(W / 2, 147, 'All simulations use the same seven-day wind and PV profile. Peak capacity requires a separate check.',
     8.45, GRAY)
c.showPage()
c.save()
doc = pdfium.PdfDocument(buf.getvalue())
for dpi, suffix in [(600, '')]:
    image = doc[0].render(scale=dpi / 72).to_pil()
    image.save(OUT / ('fig23' + suffix + '.png'), dpi=(dpi, dpi))
doc.close()
