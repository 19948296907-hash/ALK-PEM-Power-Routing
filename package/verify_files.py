"""Verify saved file lengths and SHA-256 digests without using the network."""
from pathlib import Path
import hashlib
import csv

HERE = Path(__file__).resolve().parent


def main():
    with (HERE/"MANIFEST.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or len({r["Path"] for r in rows})!=len(rows):
        raise ValueError("Missing entries or duplicated names in the manifest.")
    for r in rows:
        p = (HERE/r["Path"]).resolve()
        if not p.is_relative_to(HERE) or not p.is_file():
            raise ValueError("Missing package file or invalid path: "+r["Path"])
        raw = p.read_bytes()
        if len(raw)!=int(r["Bytes"]) or hashlib.sha256(raw).hexdigest()!=r["SHA256"]:
            raise ValueError("File differs from the manifest: "+r["Path"])
    print(f"Verified {len(rows)} files against MANIFEST.csv. The manifest excludes itself.")


if __name__ == "__main__":
    main()

