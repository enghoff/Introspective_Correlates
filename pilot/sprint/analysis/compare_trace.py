"""Post-clue trace among early-opposite family-configurations, per sweep: clue slots, converged share, median max gap.
Split by prefix ambiguity (pad, sage = clean pre-clue ambiguous) and by pre-clue separation tercile.
Usage: python compare_trace.py <jsonl> [<jsonl> ...]"""
import json, sys, statistics as st
from collections import defaultdict
MARGIN, MIN_MASS, CONV = 0.35, 0.05, 2.0
AMBIG = {"pad", "sage"}
def sense(b):
    if any(x["label_mass"] < MIN_MASS for x in b): return None
    if all(x["margin"] > MARGIN for x in b): return 0
    if all(x["margin"] < -MARGIN for x in b): return 1
    return None
for path in sys.argv[1:]:
    arms = defaultdict(dict)
    for l in open(path, encoding="utf-8"):
        r = json.loads(l)
        if r["kind"] != "history_arm": continue
        c = r["config"]; arms[(c["word"], tuple(c["layers"]), c["kind"], c["alpha"])][c["arm"]] = r["result"]
    slots = []
    for (w, L, k, a), res in arms.items():
        p0, p1 = res["push0"], res["push1"]
        if not (sense(p0["pre"]["behaviour"]) == 0 and sense(p1["pre"]["behaviour"]) == 1): continue
        sep = st.mean(x["margin"] - y["margin"] for x, y in zip(p0["pre"]["behaviour"], p1["pre"]["behaviour"]))
        for c in (0, 1):
            b0, b1 = p0[f"post{c}"]["behaviour"], p1[f"post{c}"]["behaviour"]
            gap = max(abs(x["margin"] - y["margin"]) for x, y in zip(b0, b1))
            right = sense(b0) == c and sense(b1) == c
            slots.append(dict(w=w, sep=sep, gap=gap, right=right, ok=right and gap <= CONV, width=len(L)))
    print(path.split("/")[-1], "early-opposite family-configs:", len(slots) // 2, " clue slots:", len(slots))
    def line(name, s):
        if not s: print(f"  {name:22s} n=0"); return
        print(f"  {name:22s} n={len(s):3d}  both-on-clue {sum(x['right'] for x in s):3d}  qualify {sum(x['ok'] for x in s):3d} ({100*sum(x['ok'] for x in s)/len(s):3.0f}%)"
              f"  median gap {st.median(x['gap'] for x in s):4.1f}  median pre-sep {st.median(x['sep'] for x in s):4.1f}")
    line("all", slots)
    line("ambiguous (pad,sage)", [x for x in slots if x["w"] in AMBIG])
    line("leaning", [x for x in slots if x["w"] not in AMBIG])
    for lo, hi in ((0, 8), (8, 12), (12, 99)):
        line(f"pre-sep {lo}-{hi} leaning", [x for x in slots if x["w"] not in AMBIG and lo <= x["sep"] < hi])
        line(f"pre-sep {lo}-{hi} ambiguous", [x for x in slots if x["w"] in AMBIG and lo <= x["sep"] < hi])
    print("  families with a pair:", sorted({x['w'] for x in slots if x['ok']}))
