"""Offline minimum of the sum of ALK and PEM starts at the reference split."""
import sys
sys.dont_write_bytecode = True
from itertools import groupby
from pathlib import Path
from dispatch import A0, B0, TOTAL, commands, inputs, require, results, starts, write

L = 0.40 * A0


def dp_optimum(pv):
    """Independent dynamic program over all feasible on/off pairs for each hour."""
    # Bit 1 (value 2) is ALK, bit 0 (value 1) is PEM. Both units start off.
    cost = {0: 0}
    for v in pv:
        demand = min(v, TOTAL)
        states = []
        if demand == 0:
            states.append(0)
        if 0 < demand <= B0:
            states.append(1)
        if L <= demand <= A0:
            states.append(2)
        if L < demand <= TOTAL:
            states.append(3)
        # Counts only transitions from off to on. No terminal requirement.
        cost = {u: min(c + (u & ~prev).bit_count() for prev, c in cost.items())
                for u in states}
    return min(cost.values())


def allocation(pv):
    """Construct a schedule attaining the bound for the supplied traces."""
    require(B0 > A0 > L > 0 and all(v != L for v in pv), "bound assumptions")
    x, y, n = [], [], 0
    for eligible, block in groupby(pv, key=lambda v: v >= L):
        seq = list(block)
        # This decision uses the entire block, including future hours.
        needed = eligible and max(seq) > B0
        n += int(needed)
        for v in seq:
            alk = max(L, min(A0, v - B0)) if needed else 0.0
            pem = min(B0, v - alk)
            require(abs(alk + pem - min(v, TOTAL)) < 1e-10, "hourly target")
            require((pem > 0) == (v > 0), "PEM state")
            x.append(alk)
            y.append(pem)
    return x, y, n


def run(cities, out):
    rows = []
    for city, pv in cities.items():
        x, y, n = allocation(pv)
        m = results(pv, x, y, A0, B0, 0.40)
        runs = starts(pv)
        optimal = dp_optimum(pv)
        require(m["alk_low_h"] == 0 and m["alk_starts"] == n, "ALK condition")
        require(m["pem_starts"] == runs and runs + n == optimal, "optimum")
        row = dict(city=city, positive_pv_runs=runs, required_alk_blocks=n,
                   minimum_total_starts=n + runs, dp_minimum=optimal,
                   **{"offline_" + k: v for k, v in m.items()})
        for rule, (xa, ya) in commands(pv, A0, B0).items():
            require(all(abs(a + b - min(v, TOTAL)) < 1e-10
                        for v, a, b in zip(pv, xa, ya)), "comparator hourly target")
            s = starts(xa) + starts(ya)
            row[rule + "_total_starts"] = s
            row[rule + "_minus_offline_total_starts"] = s - optimal
        rows.append(row)
    write(out, "offline_starts.csv", rows)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "rerun"
    out.mkdir(exist_ok=True)
    run(inputs()[1], out)
