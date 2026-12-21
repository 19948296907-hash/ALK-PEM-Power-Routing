"""Produce manuscript tables and quantitative figure data from paired city results."""
from statistics import median
import csv
from dispatch import write, require, commands, tick, A0, B0, RATIOS


def read(folder, stem):
    with (folder / (stem + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(folder, stem, rows):
    with (folder / (stem + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerows(rows)


def span(nums, digits=0):
    left, right = min(nums), max(nums)
    if round(left,digits) == round(right,digits):
        return f"{left:,.{digits}f}"
    return f"{left:,.{digits}f}–{right:,.{digits}f}"


def s4(folder):
    records = read(folder, "controls")
    rows = [["Assumption varied", "Value", "ALK hours below floor, A (h)",
             "ALK hours below floor, B (h)", "Additional PEM starts, B minus A",
             "PV utilization, B (%)"]]
    for variant in dict.fromkeys(x["variant"] for x in records):
        group = [r for r in records if r["variant"] == variant]
        pairs = {rule: {r["city"]:r for r in group if r["rule"] == rule} for rule in "AB"}
        a, b = pairs["A"], pairs["B"]
        if len(group) != 30 or len(a) != 15 or set(a) != set(b):
            raise ValueError(variant)
        key, value = variant.split(" ", 1)
        label = {"floor":"ALK minimum load", "window":"Averaging window",
                 "thresholds":"Start/retention thresholds"}[key]
        if value in ("40%", "6 h", "0.55/0.30"):
            value += " (reference)"
        starts = [int(b[c]["pem_starts"]) - int(a[c]["pem_starts"]) for c in a]
        low = [span([int(r["alk_low_h"]) for r in p.values()]) for p in (a, b)]
        utilization = span([float(r["pv_use_pct"]) for r in b.values()], 2)
        rows.append([label, value, *low, span(starts), utilization])
    save(folder, "Table_S4", rows)


def fig27(folder):
    data = {}
    for row in read(folder, "paired"):
        if row["basis"] != "fixed_total":
            continue
        city = row["city"]
        split = row["ratio"]
        item = data.setdefault(city, {})
        item[split] = int(row["BA_pem_starts"])
        if split == "1:4.65":
            item["CB"] = int(row["CB_alk_starts"])
    rows = [["city", "BA_pem_starts_1_to_2", "BA_pem_starts_reference",
             "BA_pem_starts_1_to_8", "CB_alk_starts_reference"]]
    for city, v in sorted(data.items(), key=lambda item:item[1]["1:4.65"]):
        rows.append([city, v["1:2"], v["1:4.65"], v["1:8"], v["CB"]])
    save(folder, "Fig27_data", rows)



def select(rows, **filters):
    return [r for r in rows if all(r[k]==v for k,v in filters.items())]


def fig10(cities, ref, out):
    middle = median(r["BA_pem_starts"] for r in ref)
    city, = [r["city"] for r in ref if r["BA_pem_starts"]==middle]
    power = cities[city]
    streams = commands(power,A0,B0)
    # Select the first day with uninterrupted positive PV, one start for
    # each comparator, and additional entries under B. Keep overnight state.
    for i in range(0,len(power),24):
        lit = [h for h in range(i,i+24) if power[h]>0]
        if not lit or lit!=list(range(lit[0],lit[-1]+1)):
            continue
        counts = {}
        for key,(_,pem) in streams.items():
            counts[key] = [h for h in lit if pem[h]>0 and (h==0 or pem[h-1]==0)]
        if len(counts["A"])==len(counts["C"])==1 and len(counts["B"])>1:
            break
    else:
        raise ValueError("No matching day")
    require((city,middle)==("Guangzhou",180) and tick(lit[0])==(1,6,9), "Figure 10 selection")
    rows=[]
    for h in range(lit[0]-1,lit[-1]+2):
        month,day,ending=tick(h)
        prev=int(h>0 and streams["B"][0][h-1]>0)
        row=dict(city=city,month=month,day=day,epw_hour_ending=ending,annual_hour_1based=h+1,
                 available_pv_W=power[h],trailing_pv_6h_W=sum(power[h-5:h+1])/6,
                 alk_floor_W=.4*A0,B_alk_on_preceding_hour=prev,
                 B_mean_threshold_W=(.30 if prev else .55)*A0)
        for key,(alk,pem) in streams.items():
            row.update({f"{key}_alk_W":alk[h], f"{key}_pem_W":pem[h],
                        f"{key}_pem_start":int(h in counts[key])})
        rows.append(row)
    write(out, "Fig10_data.csv", rows)


def run(stations,cities,capacity,paired,controls,out):
    s4(out)
    fig27(out)
    ref=select(paired,basis="fixed_total",ratio="1:4.65")
    fig10(cities,ref,out)
    base=select(capacity,basis="fixed_total",ratio="1:4.65")
    stats={rule:select(base,rule=rule) for rule in "ABC"}
    metrics=[("alk_low_h",0),("alk_on_h",0),("alk_upper_h",0),("alk_starts",0),
             ("pem_starts",0),("alk_kWh",3),("pem_kWh",3),("pv_use_pct",2)]
    save(out,"Table_4",[["annual_metric","A","B","C"]]+[
         [k]+[span([r[k] for r in stats[rule]],digits) for rule in "ABC"]
         for k,digits in metrics])
    t5=[["capacity_basis","ratio","total_W","low_h_A","additional_PEM_starts_BA",
         "pv_use_pct_A_and_C","pv_use_pct_B"]]
    s3=[["ratio","ALK_pct","low_h_A","cities_zero_low_h_B","additional_PEM_starts_BA",
         "pv_use_pct_B"]]
    comparisons=[]
    for basis in ("fixed_ALK","fixed_total"):
        for label,_ in RATIOS:
            data=select(capacity,basis=basis,ratio=label)
            a,b=(select(data,rule=r) for r in "AB")
            pairs=select(paired,basis=basis,ratio=label)
            delta=[r["BA_pem_starts"] for r in pairs]
            require(len(delta)==15 and all(r["CA_pem_starts"]==0 for r in pairs),label)
            use=[span([r["pv_use_pct"] for r in rows],2) for rows in (a,b)]
            low=span([r["alk_low_h"] for r in a])
            if basis=="fixed_ALK":
                s3.append([label,round(100*a[0]["alk_W"]/a[0]["total_W"],1),low,
                           sum(x["alk_low_h"]==0 for x in b),span(delta),use[1]])
            if basis=="fixed_ALK" or label!="1:4.65":
                t5.append(["reference" if label=="1:4.65" else basis,label,
                           f'{a[0]["total_W"]:.4f}',low,span(delta),*use])
            used=[r["BA_pv_use_pp"] for r in pairs]
            comparisons.append(dict(basis=basis,ratio=label,min_BA_PEM=min(delta),
                median_BA_PEM=median(delta),max_BA_PEM=max(delta),min_BA_pv_pp=min(used),
                max_BA_pv_pp=max(used)))
    t5[2],t5[3]=t5[3],t5[2]
    require([r["median_BA_PEM"] for r in comparisons[-3:]]==[292,180,97],"capacity medians")
    save(out,"Table_5",t5)
    save(out,"Table_S3",s3)
    write(out,"capacity_contrasts.csv",comparisons)
    meta={r["city"]:r for r in stations}
    s2,fig16,fig21,yields=[],[],[],[]
    for r in ref:
        city=r["city"]
        a,b,c=(select(stats[k],city=city)[0] for k in "ABC")
        require(abs(r["BC_alk_kWh"]+r["BC_pem_kWh"])<1e-9,"energy redistribution")
        s2.append(dict(city=city,group=meta[city]["group"],
                   ghi_kWh_m2=round(float(meta[city]["ghi_kWh_m2"]),1),
                   low_h_A=a["alk_low_h"],low_h_B=b["alk_low_h"],
                   pem_starts_A=a["pem_starts"],pem_starts_B=b["pem_starts"]))
        fig16.append(dict(city=city,B_alk_upper_pct=b["alk_upper_pct"],
                          C_alk_upper_pct=c["alk_upper_pct"],B_minus_C_alk_kWh=r["BC_alk_kWh"]))
        h,n=r["BC_alk_on_h"],r["CB_alk_starts"]
        require(h>0,"expected extra ALK hours")
        fig21.append(dict(city=city,basis=r["basis"],ratio=r["ratio"],BC_alk_on_h=h,
                          CB_alk_starts=n,equal_damage_h_per_start=h/n if n>0 else ""))
        yields.append(dict(city=city,BC_alk_kWh=r["BC_alk_kWh"],BC_pem_kWh=r["BC_pem_kWh"],
                           BC_hydrogen_g_if_ALK_plus_1_g_per_kWh=r["BC_alk_kWh"],
                           BC_hydrogen_g_if_PEM_plus_1_g_per_kWh=-r["BC_alk_kWh"]))
    fig16.sort(key=lambda row:-row["B_minus_C_alk_kWh"])
    fig21.sort(key=lambda row:(row["CB_alk_starts"]<=0,
                       row["equal_damage_h_per_start"] or -row["CB_alk_starts"],row["city"]))
    require(sum(bool(x["equal_damage_h_per_start"]) for x in fig21)==10,"damage threshold")
    write(out,"Fig16_data.csv",fig16)
    write(out,"Fig21_data.csv",fig21)
    write(out,"Table_S2.csv",s2)
    write(out,"conditional_yields.csv",yields)
    fig17=[]
    for variant in dict.fromkeys(x["variant"] for x in controls):
        pairs=select(controls,variant=variant)
        changes=[]
        for city in cities:
            a,b=(select(pairs,city=city,rule=k)[0] for k in "AB")
            changes.append(b["pem_starts"]-a["pem_starts"])
        repeated=variant in ("floor 40%","window 6 h","thresholds 0.55/0.30")
        fig17.append(dict(control=variant,reference=int(repeated),min=min(changes),
                          median=median(changes),max=max(changes)))
    require((fig17[4]["min"],fig17[4]["max"])==(237,486),"1 h control")
    write(out,"Fig17_data.csv",fig17)
    clearance=[]
    for rule,rows in stats.items():
        totals={k:sum(r[k] for r in rows) for k in
                ["alk_starts","runs_neg","runs_zero","runs_pos","alk_floor_h"]}
        fractions=[r["alk_upper_pct"] for r in rows]
        require(totals["alk_floor_h"]==0,"zero clearance need not imply upper contact")
        clearance.append(dict(rule=rule,**totals,upper_pct_min=min(fractions),
                              upper_pct_max=max(fractions)))
    require([r["alk_starts"] for r in clearance]==[5534,5245,5629],"reference run counts")
    require([r["runs_zero"] for r in clearance]==[0,4849,772],"reference contacts")
    write(out,"clearance.csv",clearance)
    vals=[r["BA_pem_starts"] for r in ref]
    return min(vals),max(vals)
