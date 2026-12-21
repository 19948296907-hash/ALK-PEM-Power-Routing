"""Section 3.5, Figures 6–7. Analytical examples with specified inputs."""
from math import pi, cos, radians
from dispatch import write, require


def ramp(period, amplitude, rate=.020):
    return 2*pi*amplitude/(period*rate)


def clearance(center, amplitude, lower=4, upper=10, rating=10):
    return min(center-amplitude-lower, upper-center-amplitude)/rating


def exposure(events, committed=.8, event_fraction=.005):
    return committed+(1-committed)*event_fraction*events


def coupling(phase, available):
    return (.8+.4*cos(radians(phase)/2))/available


def run(out, low, high):
    require((low,high)==(127,253), "reference count range")
    # The endpoints, the worked examples and the plotting domains are all retained.
    ro_values = sorted({.2+3.8*i/1000 for i in range(1001)} | {1., 40/60})
    write(out, "Fig6a_data.csv",
          [dict(Ro=ro,period_s=60*ro,recovery_s=60,limit_kW_per_s=.020,
                ramp_ratio_at_0_10_kW=ramp(60*ro,.1),ramp_ratio_at_0_50_kW=ramp(60*ro,.5))
           for ro in ro_values])
    write(out, "Fig6b_data.csv",
          [dict(center_kW=x,Sa_at_0_kW=clearance(x,0),Sa_at_0_50_kW=clearance(x,.5))
           for x in (i/100 for i in range(1001))])
    write(out, "Fig7a_data.csv",
          [dict(added_events=n,max_per_event_pct_of_remaining=100/n,
                assumed_Ex=exposure(n),reference_endpoint=int(n in (low,high)))
           for n in range(100,301)])
    write(out, "Fig7b_data.csv",
          [dict(phase_deg=t,Cp_full=coupling(t,1.),Cp_90pct=coupling(t,.9))
           for t in sorted({180*i/1000 for i in range(1001)} | {120})])
    # Joint example only. The assumed normalized tracking error is below
    # the ramp ratio, and other units have no larger terms.
    rho, sa, ex = ramp(60,.1), clearance(6,.1), exposure(low)
    cases = []
    for phase in (0,180):
        cp = coupling(phase,1.)
        terms = {"rho":rho, "one_minus_Sa":1-sa, "Ex":ex, "Cp":cp}
        worst = max(terms.values())
        cases.append(dict(phase_deg=phase,Ro=1,Sa=sa,**terms,DF=worst,
                          limiting_terms=" + ".join(k for k,v in terms.items() if v==worst)))
    require([round(r["DF"],3) for r in cases]==[1.2,.927], "joint example")
    require(round(exposure(high),3)==1.053 and exposure(200)==1, "exposure example")
    write(out, "joint_example.csv", cases)
