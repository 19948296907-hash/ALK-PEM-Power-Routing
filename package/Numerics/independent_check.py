"""Optional NumPy cross-check of dispatch decisions using integer thresholds.

This implementation imports no other script in the package. Run with Python
3.10+ and NumPy. All decisions below assume the ratings and inputs in this
study. The integer scale, overflow bounds and tie checks are specific to them.
"""
import argparse
import csv
import hashlib
from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile
import numpy as np

HERE = Path(__file__).resolve().parent
S = 9 * 10**12  # Represents 1:2 and 1:8 fixed-total splits exactly.
A, B, ALT = (n * (S // 10000) for n in (66384, 308454, 314234))
T = A + B
DESIGNS = {
    "ref": (A, B),
    "fixed_ALK_2": (A, A*2), "fixed_ALK_8": (A, A*8),
    "fixed_total_2": (T//3, 2*T//3), "fixed_total_8": (T//9, 8*T//9)
}


def check(ok, context):
    if not ok:
        raise ValueError("Failed check: " + str(context))


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as inp:
        return list(csv.DictReader(inp))


def inputs(meta, hourly, weather):
    observed = np.array([float(row[meta["city"]]) for row in hourly])
    check(len(observed)==8760 and np.all((0<=observed) & (observed<60)), "power domain")
    p = 9 * np.rint(observed * 10**12).astype("int64")
    check(np.max(np.abs(p/S - observed)) < 2e-13, "integer PV representation")
    if weather is None:
        return p
    with ZipFile(weather / meta["file"]) as z:
        name, = [f for f in z.namelist() if f.lower().endswith(".epw")]
        raw = z.read(name)
    check(hashlib.sha256(raw).hexdigest()==meta["epw_sha256"], "source hash")
    lines = raw.decode("latin1").splitlines()
    check(len(lines)==8768 and lines[0].split(",")[5]==meta["wmo_station"], "EPW header")
    rows = [r.split(",") for r in lines[8:]]
    for j, row in enumerate(rows):
        dt = datetime(2025,1,1) + timedelta(hours=j)  # Any non-leap year.
        check((dt.month,dt.day,dt.hour+1)==tuple(map(int,row[1:4])), "time")
    temp = [Decimal(r[6])*100 for r in rows]
    check(all(t==int(t) and -10000<t<9000 for t in temp), "temperature")
    tc = np.array([int(t) for t in temp], dtype="int64")
    g = np.array([int(r[13]) for r in rows], dtype="int64")
    check(np.all((g>=0) & (g<9999)), "irradiance")
    check(abs(g.sum()/1000 - float(meta["ghi_kWh_m2"]))<1e-10, "irradiation")
    raw_p = 9 * 46851 * g * np.maximum(0, 1100000 - 40*tc - 125*g)
    check(np.array_equal(raw_p, p), "EPW to integer PV")
    return raw_p


def entries(mask):
    return np.flatnonzero(np.diff(np.r_[False,mask].astype("i"))==1)


def latch(turn_on, turn_off):
    # An on/off transition persists until an opposite threshold is reached.
    j = np.arange(1, len(turn_on)+1)
    return np.maximum.accumulate(turn_on*j) > np.maximum.accumulate(turn_off*j)


def measures(x, y, p, a, b, f):
    on = x > 0
    start = entries(on)
    low = x < a*f/100
    upper = x >= a
    floor = x == a*f/100
    # The value 2 ignores off hours in a minimum taken between starts.
    state = np.where(~on, 2, np.where(low, -1, np.where(floor | upper, 0, 1)))
    run = np.minimum.reduceat(state,start) if len(start) else np.empty(0)
    check(np.all(x>=0) and np.all(y>=0) and np.max(x+y-p)<2, "nonnegative balance")
    check(x.max()<=a and y.max()<=b, "ratings")
    return dict(
        alk_low_h=(on & low).sum(), alk_on_h=on.sum(),
        alk_starts=len(start), pem_starts=len(entries(y>0)),
        alk_upper_h=upper.sum(), alk_upper_pct=100*upper.sum()/on.sum() if on.sum() else 0,
        alk_floor_h=(on & floor).sum(), runs_neg=(run==-1).sum(),
        runs_zero=(run==0).sum(), runs_pos=(run==1).sum(),
        alk_kWh=x.sum(dtype="f8")/S/1000, pem_kWh=y.sum(dtype="f8")/S/1000,
        curtailed_kWh=(p-x-y).sum(dtype="f8")/S/1000,
        pv_use_pct=100*(x+y).sum(dtype="f8")/p.sum(dtype="f8"))


def allocate(p, a, b, f=40, k=6, h=1100, l=600, g=0):
    # f and g are percentages. h and l are in units of one two-thousandth.
    d = np.minimum(a+b, p)
    prop = d.astype(float)/(a+b)*a
    prop[d==a+b] = a
    area = np.convolve(p, np.ones(k,dtype="int64"), mode="full")[:len(p)]
    width = np.minimum(np.arange(1,len(p)+1), k)
    check(int(area.max())*2000 < 2**63, "moving sum overflow")
    eligible = p*100 >= a*f
    flag = latch(eligible & (area*2000 >= h*a*width),
                 ~eligible | (area*2000 < l*a*width))
    xb = np.where(flag, np.minimum(np.minimum(a,p),np.maximum(a*f/100,area/width)), 0.)
    xc = np.where(100*p >= (a+b)*f, prop, 0.)
    out = {}
    for label,x in zip("ABC", [prop, xb, xc]):
        y = np.minimum(b, p-x)
        lost = np.where(100*y < g*b, y, 0.)
        out[label] = measures(x, y-lost, p, a, b, f)
        if g:
            out[label]["extra_curtailment_kWh"] = lost.sum()/S/1000
    return out


def starts(p, a, b, f=40):
    check(not np.any(p*100==a*f), "tie at L")
    allow, force = p*100 > a*f, p > b
    causal = latch(force, ~allow)
    early = causal | latch(force[::-1], ~allow[::-1])[::-1]
    d = np.minimum(p, a+b)
    low, high = np.maximum(a*f/100,d-b), np.minimum(a,d)
    schedules = []
    for mask, value in [(early,low), (causal,low), (causal,(low+high)/2)]:
        x = np.where(mask,value,0)
        y = d-x
        check(np.array_equal(y>0,p>0), "PEM chronology")
        s = measures(x,y,p,a,b,f)
        check(s["alk_low_h"]==0 and s["alk_starts"]==len(entries(early)), "ALK chronology")
        schedules.append(s)
    return schedules



def main(path, weather):
    counts = Counter()
    stations = records(HERE/"inputs/stations.csv")
    hourly = records(HERE/"inputs/pv_hourly_W.csv")
    check([int(r["hour_1based"]) for r in hourly]==list(range(1,8761)), "time axis")
    sizes = dict(capacity=270, controls=330, offline_starts=15, pem_floor=45,
                 minimum_grid=300, causal_starts=15, weighting=30)
    tables = {k:records(path/(k+".csv")) for k in sizes}
    check(all(len(tables[k])==n for k,n in sizes.items()), "table sizes")
    check(len({m["city"] for m in stations})==len(stations)==15, "stations")
    settings = {f"floor {f}%":(f,6,f*55//2,f*15) for f in (20,30,40,50)}
    settings.update({f"window {k} h":(40,k,1100,600) for k in (1,3,6,12)})
    for h,l in ((1000,500),(1100,600),(1200,700)):
        settings[f"thresholds {h/2000:.2f}/{l/2000:.2f}"] = (40,6,h,l)
    for meta in stations:
        city = meta["city"]
        p = inputs(meta, hourly, weather)
        rows = {name:[r for r in items if r["city"]==city] for name,items in tables.items()}
        check(all(len(rows[k])*15==n for k,n in sizes.items()), city)

        def verify(name, row, metrics):
            for key, value in metrics.items():
                tol = 1e-8 if key.endswith(("_pct","_kWh","_pp")) else 1e-12
                check(abs(float(row[key])-value)<tol, (city,name,key,row[key],value))
                counts[name] += 1

        for r in rows["capacity"]:
            key = "ref" if r["ratio"]=="1:4.65" else r["basis"]+"_"+r["ratio"][-1]
            verify("capacity",r,allocate(p,*DESIGNS[key])[r["rule"]])
        for r in rows["controls"]:
            verify("controls",r,allocate(p,A,B,*settings[r["variant"]])[r["rule"]])
        for r in rows["pem_floor"]:
            case = allocate(p,A,B,g=int(r["pem_floor_pct"]))
            res = {s+"_"+k:line.get(k,0) for s,line in case.items()
                   for k in ["pem_starts","pem_kWh","pv_use_pct","extra_curtailment_kWh"]}
            for u,v in ["BA","CA","BC"]:
                res[u+v+"_pem_starts"] = case[u]["pem_starts"] - case[v]["pem_starts"]
                res[u+v+"_pv_use_pp"] = case[u]["pv_use_pct"] - case[v]["pv_use_pct"]
            verify("pem_floor",r,res)
        grid = {(r["design"],int(r["floor_pct"])):r for r in rows["minimum_grid"]}
        for label,(a,b) in DESIGNS.items():
            for f in (20,30,40,50):
                early, low, mid = starts(p,a,b,f)
                opt = early["alk_starts"] + early["pem_starts"]
                common = dict(positive_pv_runs=mid["pem_starts"],
                              required_alk_blocks=mid["alk_starts"],
                              saturated_blocks=mid["runs_zero"],
                              dp_minimum=opt, causal_total=opt,
                              mid_zero_runs=mid["runs_zero"], mid_positive_runs=mid["runs_pos"])
                verify("minimum_grid",grid[label,f],common)
                if label=="ref" and f==40:
                    off = {"offline_"+k:v for k,v in early.items()}
                    off.update(minimum_total_starts=opt,dp_minimum=opt)
                    verify("offline_starts",rows["offline_starts"][0],off)
                    common.update(alk_on_h=mid["alk_on_h"],alk_upper_h=mid["alk_upper_h"],
                                  low_floor_h=low["alk_floor_h"],mid_floor_h=mid["alk_floor_h"],
                                  low_zero_runs=low["runs_zero"],
                                  low_alk_kWh=low["alk_kWh"],mid_alk_kWh=mid["alk_kWh"],
                                  low_pem_kWh=low["pem_kWh"],mid_pem_kWh=mid["pem_kWh"],
                                  used_kWh=mid["alk_kWh"]+mid["pem_kWh"])
                    verify("causal_starts",rows["causal_starts"][0],common)
        weighted = {r["weight"]:r for r in rows["weighting"]}
        for key,b in [("segment",B),("record",ALT)]:
            rules = allocate(p,A,b)
            base = rules["A"]
            mid = starts(p,A,b)[2]
            verify("weighting",weighted[key],dict(
                alk_W=A/S,pem_W=b/S,total_W=(A+b)/S,A_low_h=base["alk_low_h"],
                C_alk_starts=rules["C"]["alk_starts"],A_pv_use_pct=base["pv_use_pct"],
                BA_pem_starts=rules["B"]["pem_starts"]-base["pem_starts"],
                CA_pem_starts=rules["C"]["pem_starts"]-base["pem_starts"],
                minimum_total_starts=mid["alk_starts"]+mid["pem_starts"]))
    for name,n in counts.items():
        print(f"{name}.csv: {n:,} fields")
    print(f"Cross-checked {sum(counts.values()):,} fields in seven files for 15 stations.")
    print("EPW hashes and integer conversion checked." if weather else "Using packaged PV traces.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results",type=Path,default=HERE/"results")
    parser.add_argument("--weather",type=Path,help="Optional root of the original station archives")
    args = parser.parse_args()
    main(args.results,args.weather)

