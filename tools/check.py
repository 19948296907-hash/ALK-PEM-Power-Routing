"""Verify the V08 archive and optionally reproduce one city without a network."""

import argparse
import csv
import hashlib
import io
import math
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "package"
ARCHIVE = ROOT / "archive" / "ALK-PEM-V08-06.zip"
DIGEST = "f87f80d91572f9be39b7d33f11aa21c789e5d23a2173d84d186122db861ac3a2"
NUMERICS = PACKAGE / "Numerics"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify():
    """Check both representations against the digest of the supplied ZIP."""
    checksums = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    name = ARCHIVE.relative_to(ROOT).as_posix()
    require(checksums == [f"{DIGEST}  {name}"], "Unexpected SHA256SUMS entry")
    raw = ARCHIVE.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == DIGEST, "Archive SHA-256 mismatch")

    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == 88, "Unexpected ZIP inventory")
        manifest = z.read("MANIFEST.csv").decode("utf-8-sig")
        rows = list(csv.DictReader(io.StringIO(manifest, newline="")))
        index = {row["Path"]: row for row in rows}
        require(len(index) == len(rows) == 87, "Incorrect manifest size")
        require(set(index) == set(names) - {"MANIFEST.csv"}, "Manifest file set differs")

        csv_files = 0
        for path in names:
            file = PACKAGE / path
            require(file.resolve().is_relative_to(PACKAGE.resolve()), f"Path escapes package: {path}")
            data = z.read(path)
            require(file.read_bytes() == data, f"Extracted file differs: {path}")
            if path == "MANIFEST.csv":
                continue
            row = index[path]
            require(len(data) == int(row["Bytes"]), f"Size mismatch: {path}")
            require(hashlib.sha256(data).hexdigest() == row["SHA256"], f"Digest mismatch: {path}")
            if path.endswith(".csv"):
                records = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""))
                header = next(records)
                count = 0
                for count, record in enumerate(records, 1):
                    require(len(record) == len(header), f"Column count: {path}, row {count}")
                require(count == int(row["Data_rows"]), f"Row count mismatch: {path}")
                csv_files += 1
        require(csv_files == 50, "Incorrect data table count")
    print("PASS | ZIP SHA-256 | 88 matching files | 87 manifest entries | 50 CSV tables")


def select(table, **criteria):
    with (NUMERICS / "results" / table).open(encoding="utf-8-sig", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if all(r[k] == v for k, v in criteria.items())]
    require(len(rows) == 1, f"Expected one row in {table}")
    return rows[0]


def example():
    """Calculate the paired contrast first, then check the supplied tables."""
    sys.path.insert(0, str(NUMERICS))
    import dispatch

    require(Path(dispatch.__file__).resolve() == NUMERICS / "dispatch.py", "Wrong dispatch module")
    require((dispatch.A0, dispatch.B0) == (6.6384, 30.8454), "Unexpected ratings")
    city = "Guangzhou"
    pv = []
    with (NUMERICS / "inputs/pv_hourly_W.csv").open(encoding="utf-8-sig", newline="") as stream:
        data = csv.DictReader(stream)
        require(data.fieldnames.count(city) == 1, "Expected one Guangzhou column")
        for hour, row in enumerate(data, 1):
            power = float(row[city])
            require(int(row["hour_1based"]) == hour, f"Unexpected time index at hour {hour}")
            require(math.isfinite(power) and power >= 0, f"Invalid power at hour {hour}")
            pv.append(power)
    require(len(pv) == 8760, "Incomplete series")
    commands = dispatch.commands(
        pv, dispatch.A0, dispatch.B0, f=0.40, window=6, start=0.55, retain=0.30, include_c=False
    )
    a, b = (dispatch.starts(commands[rule][1]) for rule in ("A", "B"))
    values = (a, b, b - a)
    table = select("Table_S2.csv", city=city)
    pair = select("paired.csv", city=city, basis="fixed_total", ratio="1:4.65")
    expected = (int(table["pem_starts_A"]), int(table["pem_starts_B"]), int(pair["BA_pem_starts"]))
    require(values == expected == (364, 544, 180), f"Unexpected counts: {values}, tables: {expected}")
    print(f"PASS | {city} | hours={len(pv)} | A={a} | B={b} | B-A={b-a:+d}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", action="store_true", help="Also calculate the Guangzhou contrast")
    args = parser.parse_args()
    verify()
    if args.example:
        example()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, zipfile.BadZipFile, csv.Error) as exc:
        sys.exit(f"FAIL | {exc}")
