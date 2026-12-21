"""Run the analytical and dispatch calculations. Python 3.10+, standard library."""
import sys
sys.dont_write_bytecode = True
import argparse
import csv
from math import isclose
from pathlib import Path
import anchors
import criteria
import dispatch
import summarize
import offline_starts, pem_floor
import minimum_starts, anchor_checks

REFERENCE = dispatch.HERE / "results"


def matches(x,y):
    if x == y:
        return True
    try:
        return isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-9)
    except ValueError:
        return False


def verify(out):
    tested = 0
    expected = sorted(REFERENCE.glob("*.csv"))
    dispatch.require(len(expected)>0,"Missing reference files")
    dispatch.require({p.name for p in out.glob("*.csv")}=={p.name for p in expected},
                     "Result file names differ. Choose a fresh output folder.")
    for path in expected:
        with path.open(encoding="utf-8-sig",newline="") as f:
            prior = list(csv.reader(f))
        with (out/path.name).open(encoding="utf-8-sig",newline="") as f:
            now = list(csv.reader(f))
        dispatch.require(len(prior)==len(now),path.name+" row count")
        for i,(a,b) in enumerate(zip(prior,now),1):
            dispatch.require(len(a)==len(b),path.name+" column count")
            for j,(x,y) in enumerate(zip(a,b),1):
                if not matches(x,y):
                    raise ValueError(f"{path.name}, row {i}, column {j}: {x} vs {y}")
                tested += 1
    print(f"Verified {tested:,} fields across {len(expected)} CSV files.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--weather",type=Path,help="Optional root of the EnergyPlus China station ZIPs")
    p.add_argument("--out",type=Path,default=dispatch.HERE/"rerun",help="Output directory")
    args = p.parse_args()
    if args.out.resolve() in {REFERENCE.resolve(),dispatch.INPUTS.resolve(),dispatch.HERE.resolve()}:
        p.error("Please choose a separate directory for recalculation.")
    args.out.mkdir(parents=True,exist_ok=True)
    anchors.run(args.out)
    stations,cities = dispatch.inputs(args.weather)
    print("15 stations, 8,760 hours each.",
          "Verified the EPW files and recalculated PV." if args.weather else "Using derived PV series.")
    cap,pairs,ctrl = dispatch.run(cities,args.out)
    lo,hi = summarize.run(stations,cities,cap,pairs,ctrl,args.out)
    criteria.run(args.out,lo,hi)
    offline_starts.run(cities, args.out)
    pem_floor.run(cities, args.out)
    minimum_starts.run(cities, args.out)
    anchor_checks.run(cities, args.out)
    verify(args.out)


if __name__=="__main__":
    main()
