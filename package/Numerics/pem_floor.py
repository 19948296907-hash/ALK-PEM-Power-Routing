"""Stress test of the residual PEM command at the reference capacity split."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from dispatch import A0, B0, commands, inputs, require, results, write


def run(cities, out):
    rows = []
    for city, pv in cities.items():
        base = commands(pv, A0, B0)
        for pct in (0, 5, 10):
            minimum = B0 * (pct / 100)
            row = dict(city=city, pem_floor_pct=pct, pem_floor_W=minimum)
            for name, (x, y) in base.items():
                # No feedback to ALK. Unused power is curtailed.
                kept = [z if z >= minimum else 0.0 for z in y]
                require(all(z == 0 or minimum <= z <= B0 for z in kept), "PEM limit")
                stats = results(pv, x, kept, A0, B0, 0.40)
                for field in ("pem_starts", "pem_kWh", "pv_use_pct"):
                    row[name + "_" + field] = stats[field]
                lost = sum(z - t for z, t in zip(y, kept))
                row[name + "_extra_curtailment_kWh"] = lost / 1000
                require(abs(sum(x) + sum(kept) + lost -
                    sum(min(v, A0 + B0) for v in pv)) < 1e-7, "energy balance")
            for left, right in ("BA", "CA", "BC"):
                row[left + right + "_pem_starts"] = (
                    row[left + "_pem_starts"] - row[right + "_pem_starts"])
                delta = row[left + "_pv_use_pct"] - row[right + "_pv_use_pct"]
                row[left + right + "_pv_use_pp"] = 0.0 if abs(delta) < 1e-10 else delta
            rows.append(row)
    write(out, "pem_floor.csv", rows)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "rerun"
    out.mkdir(exist_ok=True)
    run(inputs()[1], out)
