"""Simulated titration on existing ledgers: per family and per arm, the weakest additive strength (at one fixed layer
site) at which the push arm reads its target sense before the clue -- chosen from pre-clue readings only. Then the P4
convergence rule after each clue. Arms are independent runs from the same clean prefix, so push0 and push1 may come
from different strengths. Usage: python titrate.py <jsonl>"""
import json, sys, statistics as st
from collections import defaultdict
MARGIN, MIN_MASS, CONV = 0.35, 0.05, 2.0
AMBIG = {"pad", "sage"}
def sense(b):
    if any(x["label_mass"] < MIN_MASS for x in b): return None
    if all(x["margin"] > MARGIN for x in b): return 0
    if all(x["margin"] < -MARGIN for x in b): return 1
    return None
arms = defaultdict(dict)   # (word, layers) -> alpha -> arm -> result
for l in open(sys.argv[1], encoding="utf-8"):
    r = json.loads(l)
    if r["kind"] != "history_arm": continue
    c = r["config"]
    if c["kind"] != "add" or c["arm"] not in ("push0", "push1"): continue
    arms[(c["word"], tuple(c["layers"]))].setdefault(c["alpha"], {})[c["arm"]] = r["result"]
by_site = defaultdict(list)
for (w, L), ladder in arms.items():
    alphas = sorted(ladder)
    pick = {}
    for s, arm in ((0, "push0"), (1, "push1")):
        for a in alphas:
            if sense(ladder[a][arm]["pre"]["behaviour"]) == s:
                pick[s] = a; break
    rec = {"w": w, "found": len(pick) == 2, "pick": pick, "ok": [False, False], "gap": [None, None]}
    if rec["found"]:
        r0, r1 = ladder[pick[0]]["push0"], ladder[pick[1]]["push1"]
        for c in (0, 1):
            b0, b1 = r0[f"post{c}"]["behaviour"], r1[f"post{c}"]["behaviour"]
            gap = max(abs(x["margin"] - y["margin"]) for x, y in zip(b0, b1))
            rec["gap"][c] = gap
            rec["ok"][c] = sense(b0) == c and sense(b1) == c and gap <= CONV
    by_site[(L[0], L[-1])].append(rec)
print(sys.argv[1].split("/")[-1], "ladders:", sorted({a for v in arms.values() for a in v}))
print("site     early-opp fams  pairs/32  fams>=1  both-clue fams  median gap  ambiguous pairs  leaning pairs")
for site, recs in sorted(by_site.items()):
    f = [r for r in recs if r["found"]]
    gaps = [g for r in f for g in r["gap"]]
    amb = sum(sum(r["ok"]) for r in f if r["w"] in AMBIG); lean = sum(sum(r["ok"]) for r in f if r["w"] not in AMBIG)
    print(f"{site[0]:2d}-{site[1]:2d}   {len(f):14d}  {sum(sum(r['ok']) for r in f):5d}/32  {sum(any(r['ok']) for r in f):7d}  "
          f"{sum(all(r['ok']) for r in f):14d}  {st.median(gaps) if gaps else float('nan'):10.1f}  {amb:8d}/{2*sum(r['w'] in AMBIG for r in f):<3d}     {lean:6d}/{2*sum(r['w'] not in AMBIG for r in f)}")
