"""Minimum number of combined starts with current PV known and no look-ahead.

At the reference split, compare two power assignments with exactly the same
two binary sequences. Check both against a dynamic program, a lower bound
and the earlier full-block schedule. Extra designs test only this bound.
"""
from itertools import groupby
from dispatch import A0, B0, TOTAL, require, results, write


def causal(pv, a, b, fraction, midpoint):
    """One step needs the current PV value, ratings and one ALK state bit."""
    lower = a * fraction
    require(b > a > lower > 0, "requires b > a > L > 0")
    online = False
    x, y = [], []
    for v in pv:
        require(v != lower, "the construction excludes an exact tie at L")
        d = min(v, a + b)
        online = v > b or (online and v > lower)
        if not online:
            alk = 0.0
        elif v >= a + b:
            # Set the saturation state exactly. Avoid cancellation in d - b.
            alk = a
        else:
            lo = max(lower, v - b)
            hi = min(a, v)
            alk = (lo + hi) / 2 if midpoint else lo
        pem = min(b, d - alk)
        require(alk == 0 or lower <= alk <= a, "ALK limit")
        require(0 <= pem <= b and (pem > 0) == (v > 0), "PEM state")
        require(abs(alk + pem - d) < 1e-10, "hourly power target")
        if midpoint and online:
            require(alk > lower and (alk == a) == (v >= a+b), "midpoint margin")
        x.append(alk)
        y.append(pem)
    return x, y


def count_blocks(pv, a, b, f):
    """R is the number of PV runs. K counts forced ALK blocks, U the saturated ones."""
    r = sum(on for on, _ in groupby(pv, key=lambda v: v > 0))
    peaks = [max(vs) for able, vs in groupby(pv, key=lambda v: v > a*f) if able]
    return r, sum(t > b for t in peaks), sum(t >= a+b for t in peaks)


def dynamic(pv, a, b, f):
    """Min-plus recurrence. Positions encode off, PEM, ALK, both."""
    inf = 2*len(pv)+1
    off, pem, alk, both = 0, inf, inf, inf
    for v in pv:
        d = min(v, a+b)
        z = min(off, pem, alk, both) if d == 0 else inf
        y = min(off+1, pem, alk+1, both) if 0 < d <= b else inf
        x = min(off+1, pem+1, alk, both) if f*a <= d <= a else inf
        xy = min(off+2, pem+1, alk+1, both) if f*a < d <= a+b else inf
        off, pem, alk, both = z, y, x, xy
    return min(off, pem, alk, both)


def compare(pv, a, b, f):
    r, k, u = count_blocks(pv, a, b, f)
    dp = dynamic(pv, a, b, f)
    x, y = causal(pv, a, b, f, False)
    xm, ym = causal(pv, a, b, f, True)
    require(all((j > 0) == (h > 0) for j, h in zip(x, xm)), "ALK sequences")
    require(all((j > 0) == (h > 0) for j, h in zip(y, ym)), "PEM sequences")
    lo, mid = [results(pv, i, j, a, b, f) for i, j in ((x, y), (xm, ym))]
    for res in (lo, mid):
        require(res["alk_starts"] == k and res["pem_starts"] == r and r+k == dp,
                "start count or dynamic program")
        require(res["runs_neg"] == 0, "floor")
    require(mid["runs_zero"] == u and mid["runs_pos"] == k-u, "unavoidable upper contacts")
    require(lo["alk_upper_h"] == mid["alk_upper_h"], "saturation")
    return dict(positive_pv_runs=r, required_alk_blocks=k, saturated_blocks=u,
                dp_minimum=dp, causal_total=k+r, alk_on_h=mid["alk_on_h"],
                alk_upper_h=mid["alk_upper_h"], low_floor_h=lo["alk_floor_h"],
                mid_floor_h=mid["alk_floor_h"], low_zero_runs=lo["runs_zero"],
                mid_zero_runs=mid["runs_zero"], mid_positive_runs=mid["runs_pos"],
                low_alk_kWh=lo["alk_kWh"], mid_alk_kWh=mid["alk_kWh"],
                low_pem_kWh=lo["pem_kWh"], mid_pem_kWh=mid["pem_kWh"],
                used_kWh=sum(min(t, a+b) for t in pv)/1000)


def run(cities, out):
    designs = {"ref": (A0, B0), "fixed_ALK_2": (A0, 2*A0),
               "fixed_ALK_8": (A0, 8*A0), "fixed_total_2": (TOTAL/3, TOTAL-TOTAL/3),
               "fixed_total_8": (TOTAL/9, TOTAL-TOTAL/9)}
    detail, grid = [], []
    for city, pv in cities.items():
        for design, (a, b) in designs.items():
            for pct in [20, 30, 40, 50]:
                s = compare(pv, a, b, pct/100)
                grid.append(dict(city=city, design=design, floor_pct=pct, alk_W=a, pem_W=b,
                                 **{k:s[k] for k in ("positive_pv_runs","required_alk_blocks",
                                    "saturated_blocks","dp_minimum","causal_total",
                                    "mid_zero_runs","mid_positive_runs")}))
                if design == "ref" and pct == 40:
                    detail.append(dict(city=city, **s))
    require(len(grid) == 300 and len(detail) == 15, "grid size")
    write(out, "causal_starts.csv", detail)
    write(out, "minimum_grid.csv", grid)

