"""Offline checks for the retrospective search audit. Python 3.10+, standard library."""
import argparse
import csv
from collections import Counter
from itertools import product
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
rules = runpy.run_path(str(BASE / "known_items.py"))
fields = rules["fields"]
groups = [group.split("|") for group in rules["groups"]]
term_fields = ("System terms", "Operation terms", "Boundary terms")
roles = ("Background and framing", "Dynamic limits", "Architecture", "Control",
         "Reliability and economics")
designs = ("Model", "Experiment", "Model and experiment", "Review",
           "Economic analysis", "Perspective")


def require(ok, context):
    if not ok:
        raise ValueError("Check failed: " + context)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def doi(row):
    return row["DOI"].strip().casefold()


def flags(row):
    return tuple(int(bool(row[t].strip())) for t in term_fields)


def summarize(records):
    table = []
    for role in (*roles, "Technical roles combined", "All original references"):
        rr = [r for r in records if r["Primary role"] == role or
              (role == "Technical roles combined" and r["Primary role"] in roles[1:]) or
              role == "All original references"]
        hits = [flags(r) for r in rr]
        row = {"Role": role, "Reports": len(rr)}
        row.update({d: sum(r["Evidence design"] == d for r in rr) for d in designs})
        row["Article PDF locator"] = sum("Article PDF" in r["Source locator"] for r in rr)
        row["Abstract or excerpt locator"] = sum(
            "abstract" in r["Source locator"].casefold() for r in rr)
        for k, ix in (("S", [0]), ("O", [1]), ("B", [2]), ("S and O", [0, 1]),
                      ("S and B", [0, 2]), ("O and B", [1, 2]), ("All three", [0, 1, 2])):
            row[k] = sum(all(hit[j] for j in ix) for hit in hits)
        row["At least two"] = sum(sum(hit) >= 2 for hit in hits)
        require(sum(row[d] for d in designs) == len(rr), "study designs")
        require(row["Article PDF locator"] + row["Abstract or excerpt locator"] == len(rr),
                "locator categories")
        table.append({k: str(v) for k, v in row.items()})
    return table


def collection_row(data, old, extra):
    k = doi(data)
    a, s, o, b, three = fields(data["Title"], data["Abstract Note"])
    return {"Original ref": old.get(k, ""), "Update row": extra.get(k, ""),
            "DOI present": str(int(bool(k))), "Abstract present": str(a),
            "S": str(int(bool(s))), "O": str(int(bool(o))), "B": str(int(bool(b))),
            "All three": str(three)}


def check_batches():
    # Expand the saved term groups, without interpreting a database's query language.
    def line(chunks, prefix="", ieee=False):
        def term(t):
            t = '"' + t + '"' if " " in t or "-" in t else t
            return '("All Metadata":' + t + ')' if ieee else t
        return " AND ".join(prefix + "(" + " OR ".join(map(term, chunk)) + ")"
                            for chunk in chunks)
    blocks = [[g[n:n+3] for n in range(0, len(g), 3)] for g in groups]
    splits = list(product(*blocks))
    expected = [[line(groups, "TS=")], [line(groups, "TITLE-ABS-KEY")],
                [line(batch) for batch in splits], [line(batch, ieee=True) for batch in splits]]
    require([len(g) for g in groups] == [10, 8, 8], "three term groups")
    for k, lines in enumerate(expected, 1):
        path, = (BASE / "Queries").glob(f"{k:02}_*.txt")
        require(path.read_text(encoding="utf-8-sig").splitlines() == lines, path.name)
    print("Reconstructed text matches 1, 1, 36 and 36 query lines. No database was queried.")


def audit(collection=None):
    evidence = read(BASE / "Evidence_117.csv")
    update = read(BASE / "Update_6.csv")
    snapshots = read(HERE / "Collection_175.csv")
    old = {doi(r): r["Ref"] for r in evidence}
    extra = {doi(r): str(j) for j, r in enumerate(update, 1)}
    require(len(old) == len(evidence) == 117 and set(old.values()) == set(map(str, range(1, 118))),
            "117 distinct cited DOIs and reference numbers")
    require(len(extra) == len(update) == 6 and not old.keys() & extra.keys() and
            "" not in old and "" not in extra, "six distinct additional DOIs")
    require([r["Added reference"] for r in update if r["Decision"] == "Added"] ==
            ["118", "119", "120"] and
            sum(r["Decision"] == "Not added" for r in update) == 3, "six decisions")
    ev = {r["Ref"]: r for r in evidence}
    up = {str(j): r for j, r in enumerate(update, 1)}
    for row in evidence + update:
        for group, col in zip(groups, term_fields):
            require(not row[col] or set(row[col].split(" | ")) <= set(group), "terms in group")
    for row in evidence:
        require(int(row["All three"]) == all(flags(row)), "original record intersection")
    require(sum(int(r["Abstract present"]) for r in evidence) == 115 and
            sum(int(r["First local entry after reported update"]) for r in evidence) == 9,
            "availability and date flags")
    by_role = summarize(evidence)
    require(by_role == read(HERE / "Role_sensitivity.csv"), "role and term counts")
    for row in by_role[-2:]:
        print(row["Role"], row["Reports"], "| S/O/B", row["S"], row["O"], row["B"],
              "| all three", row["All three"], "| at least two", row["At least two"],
              "| article PDF and abstract/excerpt locators",
              row["Article PDF locator"], row["Abstract or excerpt locator"])
    require(len(snapshots) == 175, "collection size")
    seen_old, seen_extra = set(), set()
    sums = Counter()
    for j, row in enumerate(snapshots, 1):
        require(row["Row"] == str(j), "row number")
        orig, add = row["Original ref"], row["Update row"]
        for key in ("DOI present", "Abstract present", "S", "O", "B", "All three"):
            require(row[key] in {"0", "1"}, "binary flag")
            sums[key] += int(row[key])
        bits = tuple(int(row[c]) for c in "SOB")
        require(all(bits) == int(row["All three"]), "collection intersection")
        require(bool(add) == (not orig and all(bits)), "new candidate")
        if orig:
            require(orig in ev and orig not in seen_old and row["DOI present"] == "1" and
                    bits == flags(ev[orig]) and row["Abstract present"] == ev[orig]["Abstract present"],
                    "original DOI cross-check")
            seen_old.add(orig)
        if add:
            require(row["DOI present"] == "1" and add in up and bits == flags(up[add]),
                    "additional candidates")
            seen_extra.add(add)
    require(len(seen_old) == 107 and seen_extra == set(up) and
            sums == {"DOI present": 173, "Abstract present": 173, "S": 108, "O": 70,
                     "B": 82, "All three": 20}, "collection totals")
    print("Collection 175 | S/O/B 108 70 82 | all three 20 | originally cited 14 | new 6 | added 3")
    check_batches()
    if collection:
        rows = read(collection)
        require(len(rows) == len(snapshots), "number of collection records in the supplied CSV")
        require(len({doi(r) for r in rows if doi(r)}) == 173, "distinct collection DOIs")
        def signature(record):
            return tuple(sorted((k, v) for k, v in record.items() if k != "Row"))
        require(Counter(signature(collection_row(r, old, extra)) for r in rows) ==
                Counter(signature(r) for r in snapshots), "recalculated collection flags")
        print("The supplied collection export reproduced the recorded flags.")
    else:
        print("Counts checked from recorded flags. No private metadata export was supplied.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection", type=Path, help="Optional UTF-8 CSV with Title, DOI, Abstract Note")
    audit(parser.parse_args().collection)
