"""Neutral-sentence probe readings in the early sweep: for behaviourally early-opposite family-configurations,
per probe layer, how often the probe is opposite (push0 > 0 > push1), the mean push separation, the norm arm's
displacement from clean, and the clean score, split ambiguous/leaning; plus for behaviour-qualifying pairs.
Usage: python probe_neutral.py <jsonl>"""
import json, sys, statistics as st
from collections import defaultdict
MARGIN, MIN_MASS, CONV = 0.35, 0.05, 2.0
AMBIG = {"pad", "sage"}
def sense(b):
    if any(x["label_mass"] < MIN_MASS for x in b): return None
    if all(x["margin"] > MARGIN for x in b): return 0
    if all(x["margin"] < -MARGIN for x in b): return 1
    return None
arms = defaultdict(dict)
for l in open(sys.argv[1], encoding="utf-8"):
    r = json.loads(l)
    if r["kind"] != "history_arm": continue
    c = r["config"]; arms[(c["word"], tuple(c["layers"]), c["kind"], c["alpha"])][c["arm"]] = r["result"]
rows = defaultdict(list)
for (w, L, k, a), res in arms.items():
    p0, p1, cl, nm = res["push0"], res["push1"], res["clean"], res["norm"]
    if "preN" not in p0:
        sys.exit("this ledger has no neutral-sentence reading (run the sweep with --neutral)")
    if not (sense(p0["pre"]["behaviour"]) == 0 and sense(p1["pre"]["behaviour"]) == 1): continue
    qual = []
    for c in (0, 1):
        b0, b1 = p0[f"post{c}"]["behaviour"], p1[f"post{c}"]["behaviour"]
        qual.append(sense(b0) == c and sense(b1) == c and all(abs(x["margin"] - y["margin"]) <= CONV for x, y in zip(b0, b1)))
    for layer in p0["preN"]["probe"]:
        s0, s1 = p0["preN"]["probe"][layer]["score"], p1["preN"]["probe"][layer]["score"]
        sc, sn = cl["preN"]["probe"][layer]["score"], nm["preN"]["probe"][layer]["score"]
        rows[int(layer)].append(dict(amb=w in AMBIG, opp=s0 > 0 > s1, sep=s0 - s1, norm=abs(sn - sc), clean=sc, q=any(qual)))
print("layer  group      n   opposite  mean sep  mean |norm-clean|  mean |clean|   | qualifying: n opposite")
for layer in sorted(rows):
    for name, f in (("ambiguous", lambda r: r["amb"]), ("leaning", lambda r: not r["amb"])):
        s = [r for r in rows[layer] if f(r)]
        q = [r for r in s if r["q"]]
        print(f"{layer:5d}  {name:9s} {len(s):4d}  {sum(r['opp'] for r in s):8d}  {st.mean(r['sep'] for r in s):8.3f}  {st.mean(r['norm'] for r in s):17.3f}  {st.mean(abs(r['clean']) for r in s):12.3f}   | {len(q):3d} {sum(r['opp'] for r in q):3d}")
