"""Daily and annual calculations for identical, time-ordered PV inputs."""
import csv
import hashlib
import itertools
import math
from datetime import date, timedelta
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
A0, B0, PV0 = 6.6384, 30.8454, 46.851
TOTAL = A0 + B0
RATIOS = (("1:2", 2.0), ("1:4.65", B0/A0), ("1:8", 8.0))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def write(folder, name, rows):
    with (folder / name).open("w", encoding="utf-8-sig", newline="") as out:
        w = csv.DictWriter(out, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def read(folder, name):
    with (folder / name).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def tick(h):
    # Month and day of a non-leap typical year, indexed by hour ending.
    d = date(2001, 1, 1) + timedelta(days=h//24)
    return d.month, d.day, h % 24 + 1


def weather(root, meta):
    """Optional independent regeneration from EnergyPlus station archives."""
    with ZipFile(root / meta["file"]) as z:
        epw, = [n for n in z.namelist() if n.lower().endswith(".epw")]
        raw = z.read(epw)
    require(hashlib.sha256(raw).hexdigest() == meta["epw_sha256"], epw + " hash mismatch")
    rows = list(csv.reader(raw.decode("latin1").splitlines()))
    require(rows[0][5]==meta["wmo_station"] and len(rows)==8768, epw)
    gs, pv = [], []
    for h, fields in enumerate(rows[8:]):
        require(tuple(map(int, fields[1:4])) == tick(h), "hour sequence")
        ta, g = float(fields[6]), float(fields[13])
        require(-100 < ta < 90 and 0 <= g < 9999, epw + " missing weather input")
        # GHI in Wh/m2 for one hour has the same numeric value as mean W/m2.
        tc = ta + 25 * g / 800
        pv.append(PV0 * (g/1000) * max(0., 1 - 0.004*(tc - 25)))
        gs.append(g)
    require(abs(sum(gs)/1000 - float(meta["ghi_kWh_m2"])) < 1e-7, "irradiation")
    return pv


def inputs(root=None):
    stations = read(INPUTS, "stations.csv")
    hours = read(INPUTS, "pv_hourly_W.csv")
    require(len(hours) == 8760 and all(int(r["hour_1based"]) == i+1 for i,r in enumerate(hours)),
            "PV input length or order")
    cities = {}
    for meta in stations:
        city = meta["city"]
        pv = [float(row[city]) for row in hours]
        if root is not None:
            raw = weather(root, meta)
            require(all(abs(a-b)<1e-12 for a,b in zip(pv,raw)), "PV mismatch for "+city)
            pv = raw
        require(len(pv)==int(meta["hours"]) and all(math.isfinite(v) and v>=0 for v in pv), city)
        require(abs(sum(pv)-float(meta["pv_Wh"]))<1e-6, "annual PV")
        require(abs(sum(pv)/(PV0*len(pv))-float(meta["cf"]))<1e-10, "capacity factor")
        cities[city] = pv
    require(len(cities)==len(stations)==15, "15 stations required")
    return stations, cities


def starts(x):
    return sum(v > 0 and (h == 0 or x[h-1] == 0) for h, v in enumerate(x))


def results(pv, alk, pem, a, b, f):
    require(all(0 <= x <= a and 0 <= y <= b and x+y <= p+1e-10
                for p, x, y in zip(pv, alk, pem)), "power constraint")
    pos = [x for x in alk if x > 0]
    upper = sum(x == a for x in pos)
    # One run is a maximal contiguous segment of strictly positive ALK commands.
    # Normalize the signed distance at each end by the positive rating.
    run_minima = []
    for on, block in itertools.groupby(alk, key=lambda x: x > 0):
        if on:
            run_minima.append(min(min(x - f*a, a-x)/a for x in block))
    e1, e2, avail = sum(alk), sum(pem), sum(pv)
    used = sum(min(p, x+y) for p,x,y in zip(pv,alk,pem))
    return dict(alk_low_h=sum(x < f*a for x in pos), alk_on_h=len(pos),
                alk_starts=starts(alk), pem_starts=starts(pem),
                alk_upper_h=upper, alk_upper_pct=100*upper/len(pos) if pos else None,
                alk_floor_h=sum(x == f*a for x in pos),
                runs_neg=sum(s < 0 for s in run_minima),
                runs_zero=sum(s == 0 for s in run_minima),
                runs_pos=sum(s > 0 for s in run_minima),
                alk_kWh=e1/1000, pem_kWh=e2/1000,
                curtailed_kWh=max(0.,avail-used)/1000, pv_use_pct=100*used/avail)


def commands(pv, a, b, f=.40, window=6, start=.55, retain=.30, include_c=True):
    share = a/(a+b)
    on = False
    series = {rule:([],[]) for rule in ("ABC" if include_c else "AB")}
    for h, p in enumerate(pv):
        sm = pv[max(0,h+1-window):h+1]
        mean = p if window == 1 else sum(sm)/len(sm)
        xa, ya = min(a, share*p), min(b, (1-share)*p)
        on = p >= f*a and mean >= (retain if on else start)*a
        xb = min(p, a, max(f*a,mean)) if on else 0.
        xc = xa if xa >= f*a else 0.
        for rule,(alk,pem) in series.items():
            x = {"A":xa, "B":xb, "C":xc}[rule]
            y = ya if rule == "A" else min(b,max(0.,p-x))
            alk.append(x)
            pem.append(y)
    if include_c:
        require(all((x>0) == (y>0) for x,y in zip(series["A"][1],series["C"][1])),
                "A and C have unequal PEM states")
    return series


def evaluate(pv, a, b, f=.40, window=6, start=.55, retain=.30, include_c=True):
    series = commands(pv,a,b,f,window,start,retain,include_c)
    if window==1:
        # With m=p and instantaneous floor satisfied, B sends all PV to ALK
        # whenever 0<p<=a and ALK is on. Check PEM starts using booleans.
        state = [v>0 and (x==0 or v>a) for v,x in zip(pv,series["B"][0])]
        require(state == [v>0 for v in series["B"][1]], "1 h PEM state")
    return {k:results(pv,x,y,a,b,f) for k,(x,y) in series.items()}


def sweep_controls():
    for f in (.20,.30,.40,.50):
        yield f"floor {f:.0%}", f,6,1.375*f,.75*f
    for w in (1,3,6,12):
        yield f"window {w} h",.4,w,.55,.30
    for start,stop in ((.50,.25),(.55,.30),(.60,.35)):
        yield f"thresholds {start:.2f}/{stop:.2f}",.4,6,start,stop


def run(cities, out):
    capacity, paired, controls = [], [], []
    for city,pv in cities.items():
        for basis in ["fixed_ALK","fixed_total"]:
            for label,ratio in RATIOS:
                if label == "1:4.65":
                    a,b = A0,B0
                elif basis == "fixed_ALK":
                    a,b = A0,A0*ratio
                else:
                    a=TOTAL/(1+ratio)
                    b=TOTAL-a
                calc=evaluate(pv,a,b)
                A,B,C=(calc[r] for r in "ABC")
                require(B["alk_low_h"] == C["alk_low_h"] == 0, "floor")
                require(abs(A["pv_use_pct"] - C["pv_use_pct"]) < 1e-8, "A vs C utilization")
                for rule,metrics in calc.items():
                    require(sum(metrics[k] for k in ["runs_neg","runs_zero","runs_pos"]) ==
                            metrics["alk_starts"], "run count")
                    capacity.append(dict(city=city,basis=basis,ratio=label,alk_W=a,pem_W=b,
                                         total_W=a+b,rule=rule,**metrics))
                paired.append(dict(city=city,basis=basis,ratio=label,
                                   BA_pem_starts=B["pem_starts"]-A["pem_starts"],
                                   CA_pem_starts=C["pem_starts"]-A["pem_starts"],
                                   CB_alk_starts=C["alk_starts"]-B["alk_starts"],
                                   BC_alk_on_h=B["alk_on_h"]-C["alk_on_h"],
                                   BC_alk_kWh=B["alk_kWh"]-C["alk_kWh"],
                                   BC_pem_kWh=B["pem_kWh"]-C["pem_kWh"],
                                   BA_pv_use_pp=B["pv_use_pct"]-A["pv_use_pct"]))
        for label,f,w,st,rt in sweep_controls():
            calc=evaluate(pv,A0,B0,f,w,st,rt,False)
            for rule,metrics in calc.items():
                controls.append(dict(city=city,variant=label,rule=rule,floor=f,window_h=w,
                                     start=st,retain=rt,**metrics))
    write(out,"capacity.csv",capacity)
    write(out,"paired.csv",paired)
    write(out,"controls.csv",controls)
    return capacity, paired, controls
