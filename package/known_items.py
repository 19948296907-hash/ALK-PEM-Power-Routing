"""Check the three term groups in a Zotero CSV (UTF-8, with abstracts).
Usage: python known_items.py Zotero.csv
Place this script next to Evidence_117.csv. No third-party modules or network needed.
For repeated DOIs use the earliest Date Added, then the most complete abstract.
"""
import csv, re, unicodedata, sys
from pathlib import Path
from collections import Counter
groups = [
 'alkaline electrolyzer|AEL|AWE|ALK|PEM electrolyzer|PEMWE|PEMEL|hybrid|heterogeneous|multi-electrolyzer',
 'power allocation|power sharing|load following|scheduling|dispatch|state transition|rolling optimization|model predictive control',
 'HTO|gas crossover|BOP|balance of plant|degradation|lifetime|LCOH|techno-economic']
def normalized(s):
    return ' '+' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',s or '').casefold()))+' '
def fields(title,abstract):
    hay=[normalized(title),normalized(abstract)]
    hits=[' | '.join(t for t in group.split('|') if any(normalized(t) in h for h in hay)) for group in groups]
    return [int(bool((abstract or '').strip())),*hits, int(all(hits))]
def readcsv(f):
    with open(f,encoding='utf-8-sig',newline='') as src:
        return list(csv.DictReader(src))
def key(row):
    return (row.get('DOI') or '').strip().casefold()
def main(path):
    prior=readcsv(Path(__file__).with_name('Evidence_117.csv'))
    assert len(prior)==117
    z={}
    for row in sorted(readcsv(path),key=lambda x:(x.get('Date Added') or 'z',-len(x.get('Abstract Note') or ''))):
        z.setdefault(key(row),row)
    if not z or not all(k in next(iter(z.values())) for k in ['Title','DOI','Abstract Note']):
        raise ValueError('Expected a Zotero CSV with headers Title, DOI and Abstract Note')
    out=[]
    for p in prior:
        r=z.get(key(p))
        hit=fields(r.get('Title'),r.get('Abstract Note')) if r else ['','','','','']
        out.append([p['Ref'],p['DOI'],int(r is not None),*hit])
    dest=Path('local_check.csv')
    with dest.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Ref','DOI','In export','Abstract present','System terms','Operation terms','Boundary terms','All three'])
        w.writerows(out)
    print('DOIs, abstracts, system, operation, boundary, intersection:',[sum(bool(row[i]) for row in out) for i in range(2,8)])
if __name__=='__main__': main(sys.argv[1])
