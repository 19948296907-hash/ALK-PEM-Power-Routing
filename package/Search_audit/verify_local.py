"""Check the local comparison and historical crosswalk. No network access."""
import argparse
import csv
from collections import Counter
from itertools import product
from pathlib import Path
import re
import runpy
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
terms = runpy.run_path(str(ROOT / "known_items.py"))
groups = [g.split("|") for g in terms["groups"]]


def check(ok, message):
    if not ok:
        raise ValueError("Check failed: " + message)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def key(r):
    return r["DOI"].strip().casefold()


def pair(title, abstract):
    def normalize(s):
        return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", s).casefold()))
    s = normalize(title) + " # " + normalize(abstract)
    return int(bool(re.search(r"\b(?:alkaline|alk|aels?|awes?|awels?|awec)\b", s)
                    and re.search(r"\b(?:pem\w*|proton exchange membrane|polymer electrolyte membrane)\b", s)))


def batches(matches):
    blocks = []
    for names, g in zip(matches, groups):
        hits = names.split(" | ") if names else []
        blocks.append(sorted({g.index(term)//3+1 for term in hits}))
    return ["-".join(map(str,c)) for c in product(*blocks)]


def analyze(title, abstract):
    presence, s, o, b, _ = terms["fields"](title, abstract)
    return (presence, int(bool(s)), int(bool(o)), int(bool(b)), pair(title,abstract),
            " | ".join(batches((s,o,b)))), (s,o,b)


def signature(r):
    return tuple(int(r[t]) for t in ["Abstract","S","O","B","Both_technologies"]) + (r["Batches"],)


def verify_export(file, previous, records, screened):
    # Compare the multiset of result flags. The private CSV need not share the saved row order.
    inputs = read(file)
    valid = []
    years = Counter()
    for r in inputs:
        f = r.get("Publication Year","") or r.get("Date","") or ""
        year = re.search(r"(?<!\d)(?:17|18|19|20)\d{2}(?!\d)", f)
        y = int(year.group()) if year else 0
        if 2000 <= y <= 2026:
            valid.append(r)
        else:
            years["earlier" if 0 < y < 2000 else "unknown" if not y else "later"] += 1
    check(len(inputs)==533 and len(valid)==500 and years=={"earlier":18,"unknown":15}, "year counts")
    check(len({key(r) for r in valid if key(r)})==420, "different populated DOIs")
    expected, got = Counter(), Counter()
    observed = set()
    for r in records:
        s = screened.get(r["Screen"])
        iden = key(s) if s else ""
        expected[(int(r["DOI_present"]),r["Previous_ref"],signature(r),iden)] += 1
    lookup = {key(s):s for s in screened.values()}
    for r in valid:
        sig, matches = analyze(r["Title"],r["Abstract Note"])
        doi = key(r)
        cited = previous.get(doi, "")
        if not cited and (sum(sig[1:4])>=2 or sig[4]):
            q = lookup[doi]
            check(matches == tuple(q[g+" terms"] for g in "SOB"), "screen terms")
            if not doi:
                check(q["Report if DOI absent"]==r["Title"],"unidentified report")
            observed.add(doi)
        else:
            doi = ""
        got[(int(bool(key(r))),cited,sig,doi)] += 1
    check(got==expected and observed==set(lookup), "metadata export")
    print("Optional export reproduces the dated item counts, flags, batches and candidate terms.")


def main(file=None):
    base = read(ROOT/"Evidence_117.csv")
    updates = read(ROOT/"Update_6.csv")
    extra = read(ROOT/"Additional_9.csv")
    old = {key(r):r["Ref"] for r in base}
    old.update({key(r):r["Added reference"] for r in updates if r["Decision"]=="Added"})
    previous = {j:k for k,j in old.items()}
    cited = {key(r):r["Ref"] for r in extra}
    check(len(old)==120 and len(cited)==9 and not cited.keys() & old.keys(), "129 different cited DOIs")
    check(set(cited.values())==set(map(str,range(121,130))), "additional numbers")
    ledger = read(HERE/"Bibliography_129.csv")
    listed = {**old, **cited}
    check(len(ledger)==129 and all(listed[key(r)]==r["Ref"]==str(i) and
          r["Crossref_identifier_match"]==r["Normalized_title_match"]=="1" and
          r["Record_URL"].casefold()=="https://api.crossref.org/works/"+key(r)
          for i,r in enumerate(ledger,1)),"registered DOI links")
    ident = read(HERE/"Identity_120.csv")
    check(len(ident)==120 and all(previous[r["Ref"]]==key(r) for r in ident), "identity crosswalk")
    check(Counter(r["Classification"] for r in ident)=={"both":101,"title":10,"no_file":8,"neither":1},
          "identity checks")
    plan = read(HERE/"Planning_117.csv")
    check(len(plan)==117 and all(key(r)==key(base[i]) and r["Ref"]==base[i]["Ref"] and
          r["Local_late"]==base[i]["First local entry after reported update"] for i,r in enumerate(plan)),
          "original crosswalk links")
    def count(rows, *keys):
        return sum(all(r[k]=="1" for k in keys) for r in rows)
    check([count(plan,k) for k in ("Local_late","Mar_list","May_plan","Reserve","Collection")]==
          [9,16,107,26,107] and count(plan,"Reserve","May_plan")==26 and
          count(plan,"Collection","May_plan")==98 and count(plan,"Local_late","May_plan")==0 and
          count(plan,"Local_late","Mar_list")==1, "planning overlaps")
    records = read(HERE/"Library_500.csv")
    screened = {r["Screen"]:r for r in read(HERE/"Screen_65.csv")}
    check(len(records)==500 and len(screened)==65, "record counts")
    check([count(records,k) for k in ("Collection","DOI_present","Abstract","S","O","B","Both_technologies")]==
          [175,480,386,171,84,122,57], "availability and groups")
    check(Counter(sum(signature(r)[1:4]) for r in records)=={0:263,1:120,2:94,3:23}, "term intersections")
    check(count(records,"S","O","B","Collection")==20 and
          sum(len(r["Batches"].split(" | ")) for r in records if r["Batches"])==48, "batch total")
    check(sum(bool(r["Previous_ref"]) for r in records)==125 and
          {r["Previous_ref"] for r in records if r["Previous_ref"]}==set(previous), "prior bibliography")
    checked, added = set(), set()
    for idx,r in enumerate(records,1):
        check(r["Row"]==str(idx), "item index")
        n = sum(signature(r)[1:4])
        check(bool(r["Batches"])==(n==3), "three-group rule")
        check(bool(r["Screen"])==(not r["Previous_ref"] and (n>=2 or r["Both_technologies"]=="1")),
              "selection rule")
        if n==3 and r["Previous_ref"]:
            fields = (base+updates)[int(r["Previous_ref"])-1]
            check(r["Batches"]==" | ".join(batches([fields[k+" terms"] for k in
                     ["System","Operation","Boundary"]])), "batches for cited items")
        if not r["Screen"]:
            continue
        s = screened[r["Screen"]]
        checked.add(s["Screen"])
        check(r["Row"]==s["Row"] and r["Abstract"]=="1" and key(s) not in old and
              r["Both_technologies"]==s["Both technologies"] and
              int(r["DOI_present"])==bool(key(s)), "candidate links")
        matches = [s[k+" terms"] for k in "SOB"]
        check(r["Batches"]==" | ".join(batches(matches)) and
              all(bool(x)==int(r[k]) for k,x in zip("SOB",matches)), "candidate matches")
        if s["Ref"]:
            check(cited[key(s)]==s["Ref"] and s["Decision"]=="Add", "added study")
            added.add((s["Ref"],n))
        if s["Update row"]:
            q = updates[int(s["Update row"])-1]
            check(key(s)==key(q) and q["Decision"]=="Not added" and
                  s["Decision"]=="Previous decision", "earlier decisions")
        check(bool(s["Reason or comparison"] and s["Basis"]),"decision rationale")
    check(checked==set(screened) and len({key(s) for s in screened.values()})==65, "screen links")
    check(Counter(s["Decision"] for s in screened.values())==
          {"Add":8,"Previous decision":3,"Outside focused comparison":54}, "decisions")
    check({n for n,_ in added}==set(map(str,range(122,130))) and
          Counter(k for _,k in added)=={2:4,1:4}, "sensitivity of the eight additions")
    previous_collection = read(HERE/"Collection_175.csv")
    def shared(r, item_key, abstract_key, doi_key):
        return (r[item_key], r[abstract_key], r[doi_key], r["S"], r["O"], r["B"])
    def link(r):
        if r["Original ref"]:
            return r["Original ref"]
        if r["Update row"]:
            return updates[int(r["Update row"])-1]["Added reference"]
        return ""
    first = Counter((link(r),r["Abstract present"],r["DOI present"],r["S"],r["O"],r["B"])
                    for r in previous_collection)
    second = Counter(shared(r,"Previous_ref","Abstract","DOI_present") for r in records
                     if r["Collection"]=="1")
    check(first==second,"nested collection flags")
    check({r["Previous_ref"] for r in records if r["Collection"]=="1" and r["Previous_ref"]
           and int(r["Previous_ref"])<118}=={r["Ref"] for r in plan if r["Collection"]=="1"},
          "original collection links")
    check(sum(1 for r in records if r["Previous_ref"] and r["Batches"])==17, "cited intersection")
    check(Counter(min(2,sum(signature(r)[1:4])) if not r["Batches"] else 3
                  for r in records if r["Screen"] and sum(signature(r)[1:4])>=2)=={2:43,3:6},
          "screened overlap")
    check(sum(1 for r in records if r["Screen"] and sum(signature(r)[1:4])<2)==16,
          "additional technology flags")
    check(sum(not key(s) for s in screened.values())==1, "one report without DOI")
    check(all(not s["B terms"] for s in screened.values() if s["Decision"]=="Add"),"boundary terms")
    check(all((r["Title_prefix"],r["DOI_hit"],r["File_found"])==
              {"both":("1","1","1"), "title":("1","0","1"), "neither":("0","0","1"),
               "no_file":("0","0","0")}[r["Classification"]] for r in ident), "identity flags")
    print("500 dated library items. 23 match three groups, 94 exactly two. 48 item-batch pairs.")
    print("65 candidates outside [1-120]. Three prior decisions, 54 outside scope, eight additions.")
    print("Related article [121] entered by source checking. 129 distinct reference DOIs.")
    if file:
        verify_export(file, old, records, screened)
    else:
        print("Recorded results checked. No original library or historical search reconstructed.")


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--library",type=Path,help="Optional private bibliographic CSV")
    main(p.parse_args().library)

