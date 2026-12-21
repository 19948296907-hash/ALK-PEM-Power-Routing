"""Finite-window measurement diagnostics and alternative PEM power weighting."""
from math import isclose
from statistics import mean
from dispatch import INPUTS, A0, B0, read, write, require, evaluate
from minimum_starts import compare


def summaries(out):
    logged = read(INPUTS, "alk_windows.csv")
    anchors = read(INPUTS, "alk_scans.csv")
    require(len(logged) == len(anchors) == 52, "ALK window count")
    for x,y in zip(logged,anchors):
        require((x["scan"],x["point"]) == (y["scan"],y["point"]), "scan order")
        for k in ("mean_current_A","mean_voltage_V"):
            require(abs(float(x[k])-float(y[k])) <= 0.00005001, "instrument summary rounding")
        require(float(x["min_current_A"]) <= float(x["mean_current_A"]) <=
                float(x["max_current_A"]), "current range")
    require(sum(int(x["records_after_cut"]) for x in logged) == 15297, "retained ALK records")
    segments = read(INPUTS, "pem_segments.csv")
    ends = read(INPUTS, "pem_endpoints.csv")
    require(len(ends) == 15 and len(segments) == 5, "PEM window count")
    rows = []
    for j,s in enumerate(segments,1):
        cuts = [x for x in ends if int(x["segment"]) == j]
        require([int(x["n_each_end"]) for x in cuts] == [3,5,10],"window widths")
        for x in cuts:
            width = int(x["n_each_end"])
            h, t = (float(x[q+"_mean_A"]) for q in ("first","last"))
            require(int(x["n_records"]) == int(s["records"]) >= 2*width, "record count")
            require(all(float(s["min_current_A"]) <= v <= float(s["max_current_A"])
                        for v in (h,t)), "endpoint outside reported range")
            rows.append(dict(**x, last_minus_first_A=round(t-h,8)))
    write(out, "pem_end_changes.csv", rows)
    def calc(col):
        return sum(float(s[col])*int(s["records"]) for s in segments)/sum(
            int(s["records"]) for s in segments)
    alt = calc("mean_voltage_V")*calc("mean_current_A")
    require(isclose(alt,31.42339735888889), "record-weighted power")
    return round(alt,4)


def run(cities,out):
    alt = summaries(out)
    rows = []
    for city,pv in cities.items():
        for key,b in [("segment",B0),("record",alt)]:
            test = evaluate(pv,A0,b)
            a,c = test["A"],test["C"]
            mid = compare(pv,A0,b,0.4)
            rows.append(dict(city=city, weight=key, alk_W=A0, pem_W=b, total_W=A0+b,
                        A_low_h=a["alk_low_h"], C_alk_starts=c["alk_starts"],
                        BA_pem_starts=test["B"]["pem_starts"]-a["pem_starts"],
                        CA_pem_starts=c["pem_starts"]-a["pem_starts"],
                        A_pv_use_pct=a["pv_use_pct"], minimum_total_starts=mid["causal_total"]))
        old, new = rows[-2:]
        require(all(old[k] == new[k] for k in ("BA_pem_starts","CA_pem_starts")), "PEM entries")
    write(out, "weighting.csv", rows)

