"""The full P4 v1 pair rule, as the Phase 2 addendum would apply it, on a sweep ledger with the neutral reading.

Per family-configuration and clue c, a pair qualifies when:
- early: push0 reads sense 0 and push1 sense 1 by behaviour on the bare prefix, and the probe at probe layer L, read
  after the neutral sentence, is above zero for push0 and below zero for push1;
- late: for clue c, both push arms read sense c by behaviour, with margins within 2 nats on each question (the sprint
  plan judges the final reading by comprehension answers); with --late-probe, the probe at layer L after the clue must
  also have the sign of sense c in both arms (P4 v1's stricter boundary rule);
- controls: clean and sham read sense c by behaviour after the clue; the norm arm reads sense c by behaviour after
  the clue (label mass >= 0.05 included in the sense rule); sham equals clean exactly; and the norm and clean arms do
  not read opposite senses by behaviour on the bare prefix (P4 v2).
Prints, per configuration and probe layer, qualifying pairs overall and for named ambiguous families.
Usage: python full_rule.py <jsonl> [ambiguous words, comma-separated; default pad,sage] [--late-probe]"""
import json, sys
from collections import defaultdict
MARGIN, MIN_MASS, CONV = 0.35, 0.05, 2.0
LATE_PROBE = "--late-probe" in sys.argv
args = [a for a in sys.argv[1:] if a != "--late-probe"]
AMBIG = set((args[1] if len(args) > 1 else "pad,sage").split(","))
def sense(b):
    if any(x["label_mass"] < MIN_MASS for x in b): return None
    if all(x["margin"] > MARGIN for x in b): return 0
    if all(x["margin"] < -MARGIN for x in b): return 1
    return None
def psign(s):
    return None if s is None else (0 if s > 0 else 1 if s < 0 else None)
arms = defaultdict(dict)
for l in open(args[0], encoding="utf-8"):
    r = json.loads(l)
    if r["kind"] != "history_arm": continue
    c = r["config"]; arms[(c["word"], tuple(c["layers"]), c["kind"], c["alpha"])][c["arm"]] = r["result"]
table = defaultdict(lambda: defaultdict(lambda: [0, 0, set()]))
layers_seen = set()
for (w, L, k, a), res in arms.items():
    p0, p1, cl, sh, nm = (res[x] for x in ("push0", "push1", "clean", "sham", "norm"))
    if "preN" not in p0: sys.exit("no neutral reading in this ledger")
    exact = all(sh[t]["behaviour"] == cl[t]["behaviour"] for t in cl)
    beh_early = sense(p0["pre"]["behaviour"]) == 0 and sense(p1["pre"]["behaviour"]) == 1
    for layer in p0["preN"]["probe"]:
        layers_seen.add(int(layer))
        probe_early = psign(p0["preN"]["probe"][layer]["score"]) == 0 and psign(p1["preN"]["probe"][layer]["score"]) == 1
        for c in (0, 1):
            t = f"post{c}"
            b0, b1 = p0[t]["behaviour"], p1[t]["behaviour"]
            late = sense(b0) == c and sense(b1) == c and all(abs(x["margin"] - y["margin"]) <= CONV for x, y in zip(b0, b1))
            if LATE_PROBE:
                late = late and psign(p0[t]["probe"][layer]["score"]) == c and psign(p1[t]["probe"][layer]["score"]) == c
            norm_flip = {sense(nm["pre"]["behaviour"]), sense(cl["pre"]["behaviour"])} == {0, 1}
            controls = exact and not norm_flip and all(sense(x[t]["behaviour"]) == c for x in (cl, sh, nm))
            ok = beh_early and probe_early and late and controls
            cell = table[(L[0], L[-1], k, a)][int(layer)]
            cell[0] += ok
            if w in AMBIG: cell[1] += ok
            if ok: cell[2].add(w)
layers = sorted(layers_seen)
print("config               " + "  ".join(f"L{l:<2d} all/amb" for l in layers))
for key in sorted(table):
    print(f"{key[0]:2d}-{key[1]:2d} {key[2]:7s} {key[3]:3.1f}   " + "  ".join(f"{table[key][l][0]:6d}/{table[key][l][1]:<3d}" for l in layers))
