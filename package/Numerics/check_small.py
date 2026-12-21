"""Exhaustive check of short traces, separate from the annual simulations.

Use a=4, b=7 and L=2. The alphabet includes curtailment, saturation, both
ratings and a low partial load. It deliberately excludes v=L. At v=L,
turning ALK on forces PEM off, so the proof for the study does not apply.
"""
from itertools import product
import sys
sys.dont_write_bytecode = True
from dispatch import require
from minimum_starts import causal, count_blocks, dynamic

A, B, L = 4, 7, 2
levels = (0, 1, 3, A, 5, B, 8, 10, A+B, A+B+1)


def feasible(v):
    # With integer demand, half-unit increments reach every feasible on/off pair.
    d = min(v, A + B)
    return sorted({(int(x > 0), int(2*d > x)) for x in [0, *range(2*L, 2*A+1)]
                   if 0 <= 2*d-x <= 2*B})


states = {v:feasible(v) for v in levels}


def brute(pv):
    # Enumerate complete paths, without an optimization recurrence.
    best = 2*len(pv)
    for path in product(*(states[v] for v in pv)):
        old = (0, 0)
        changes = 0
        for current in path:
            changes += int(current[0]>old[0]) + int(current[1]>old[1])
            old = current
        best = min(best, changes)
    return best


def test(pv):
    lower = L/A
    r, k, u = count_blocks(pv, A, B, lower)
    optimum = brute(pv)
    require(optimum == r+k == dynamic(pv,A,B,lower), f"minimum for {pv}")
    for mid in (False,True):
        x, y = causal(pv,A,B,lower,mid)
        old = (0,0)
        cost = 0
        for v,i,j in zip(pv,x,y):
            current = int(i>0), int(j>0)
            require(current in states[v] and i+j==min(v,A+B), f"power for {pv}")
            cost += int(current[0]>old[0]) + int(current[1]>old[1])
            old = current
        require(cost == optimum, f"constructed minimum for {pv}")
        if mid:
            require(all(i==0 or i>L for i in x), "lower contact")
            require(all((i==A)==(v>=A+B) for i,v in zip(x,pv)), "upper contact")
    require(u<=k, "saturated block count")


if __name__=="__main__":
    for trace in product(levels, repeat=4):
        test(trace)
    print(f"Checked all {len(levels)**4:,} four-step traces on the stated alphabet.")
    # An exact tie can invalidate the attaining construction. Force both units
    # at either end and allow ALK alone or PEM alone in between.
    tie = (8, L, 8)
    require(dynamic(tie,A,B,L/A)==3, "exact-floor boundary")
    print("At v=(8,2,8) an exact tie requires three starts. The study excludes this case.")

