"""Section 7.1. Analyze derived laboratory summaries without instrument logs."""
from statistics import mean, median, stdev, linear_regression, correlation
from dispatch import INPUTS, read, write, require, A0, B0


def run(out):
    raw = read(INPUTS, "alk_scans.csv")
    scans = {k:[s for s in raw if int(s["scan"])==k] for k in [1,2]}
    require(len(raw)==52 and all(len(x)==26 for x in scans.values()), "ALK shape")
    curve = []
    for i,(x,y) in enumerate(zip(scans[1],scans[2]), 1):
        require(x["point"]==y["point"]==str(i), "ALK point order")
        require(x["set_voltage_V"]==y["set_voltage_V"], "ALK unmatched set points")
        v0 = float(x["set_voltage_V"])
        v = mean([float(z["mean_voltage_V"]) for z in (x,y)])
        ia,ib = (float(z["mean_current_A"]) for z in (x,y))
        current = (ia+ib)/2
        # The first scan is the denominator of the relative difference.
        curve.append(dict(set_voltage_V=v0,voltage_V=v,current_A=current,
                          density_mA_cm2=1000*current/15,
                          absolute_difference_pct=100*abs(ib-ia)/ia,
                          fit_included=int(v0>=1.70)))
    fit = [q for q in curve if q["fit_included"]]
    require(len(fit)==16 and fit==[q for q in curve if q["density_mA_cm2"]>=23], "fit interval")
    voltages, currents = ([q[k] for q in fit] for k in ("voltage_V","current_A"))
    # The swept input is voltage. Fit I = gain*V + offset, then rearrange.
    gain, offset = linear_regression(voltages,currents)
    intercept, slope = -offset/gain, 1/gain
    r2 = correlation(voltages,currents)**2
    for q in curve:
        q["fitted_voltage_V"] = intercept+slope*q["current_A"] if q["fit_included"] else ""
    diff = [q["absolute_difference_pct"] for q in curve]
    high, = [q for q in curve if q["set_voltage_V"]==2]
    alk_power = high["voltage_V"]*high["current_A"]
    segments = read(INPUTS, "pem_segments.csv")
    require(len(segments)==5, "PEM segment count")
    for q in segments:
        for s in ("voltage_V","current_A"):
            lo,m,hi = [float(q[k+"_"+s]) for k in ("min","mean","max")]
            require(lo<=m<=hi, "PEM segment range")
    n = [int(q["records"]) for q in segments]
    require(sum(n)==240 and min(n)>0, "PEM record count")
    amps = [float(q["mean_current_A"]) for q in segments]
    volts = [float(q["mean_voltage_V"]) for q in segments]
    pem_power = mean(amps)*mean(volts)
    require((round(alk_power,4),round(pem_power,4))==(A0,B0), "reference powers")
    require(abs(intercept-1.684184608)<1e-8 and abs(slope-.099937244)<1e-8
            and abs(r2-.990572885)<1e-8, "regression direction or fit interval")
    summary = dict(alk_points=len(curve),mean_relative_difference_pct=mean(diff),
                   median_relative_difference_pct=median(diff),max_relative_difference_pct=max(diff),
                   fit_points=len(fit),fit_I_on_V_gain_A_per_V=gain,fit_I_on_V_offset_A=offset,
                   rearranged_intercept_V=intercept,rearranged_slope_V_per_A=slope,r_squared=r2,
                   alk_mean_voltage_at_2V_V=high["voltage_V"],alk_current_at_2V_A=high["current_A"],
                   alk_density_at_2V_mA_cm2=high["density_mA_cm2"],alk_reference_W=alk_power,
                   pem_records=sum(n),pem_segments=len(segments),pem_voltage_V=mean(volts),
                   pem_mean_A=mean(amps),pem_min_segment_mean_A=min(amps),pem_max_segment_mean_A=max(amps),
                   pem_sample_sd_A=stdev(amps),pem_cv_pct=100*stdev(amps)/mean(amps),
                   pem_record_weighted_mean_A=sum(k*x for k,x in zip(n,amps))/sum(n),
                   pem_reference_W=pem_power,alk_dispatch_W=A0,pem_dispatch_W=B0)
    write(out, "anchors.csv", [dict(metric=k,value=v) for k,v in summary.items()])
    write(out, "Fig26a_data.csv", curve)
    write(out, "Fig26b_data.csv", segments)
