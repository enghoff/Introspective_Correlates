"""Exploratory summary of a Phase 1 sweep ledger (pilot/sprint/explore_histories.py): per configuration, over families.

Behaviour margins are order-averaged log-odds for sense 0 over sense 1 on each comprehension question (nats; > 0 favours
sense 0). For each configuration: how many families get opposite early readings from push0/push1 by the sweep's own
rule (both questions beyond 0.35 nats with label mass >= 0.05), the mean pre-clue margin separation push0 - push1, the
random-direction (norm) arm's displacement from clean, the sham's exactness, the probe's pre-clue separation, and the
P4 pair rule after each clue (both arms on the clue's sense on both questions, margins within 2 nats).
Usage: python analyse_sweep.py <sweep jsonl>
"""
import json
import sys
from collections import defaultdict

MARGIN, MIN_MASS, CONVERGE = 0.35, 0.05, 2.0


def sense_of(beh):
    if any(b["label_mass"] < MIN_MASS for b in beh):
        return None
    if all(b["margin"] > MARGIN for b in beh):
        return 0
    if all(b["margin"] < -MARGIN for b in beh):
        return 1
    return None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
arms = defaultdict(dict)
for r in rows:
    if r["kind"] != "history_arm":
        continue
    c = r["config"]
    arms[(c["layers"][0], c["layers"][-1], c["kind"], c["alpha"], c["word"])][c["arm"]] = r["result"]

by_config = defaultdict(list)
sham_inexact = 0
clean_pre_sense = {}
for (a, b, kind, alpha, word), res in arms.items():
    if not {"clean", "sham", "norm", "push0", "push1"} <= set(res):
        continue
    for when in res["clean"]:
        if res["sham"][when]["behaviour"] != res["clean"][when]["behaviour"]:
            sham_inexact += 1
    clean_pre_sense[word] = (sense_of(res["clean"]["pre"]["behaviour"]), [round(x["margin"], 1) for x in res["clean"]["pre"]["behaviour"]])
    p0, p1, cl, nm = (res[x]["pre"]["behaviour"] for x in ("push0", "push1", "clean", "norm"))
    early = sense_of(p0) == 0 and sense_of(p1) == 1
    sep = mean([x["margin"] - y["margin"] for x, y in zip(p0, p1)])
    norm_shift = mean([abs(x["margin"] - y["margin"]) for x, y in zip(nm, cl)])
    layers = list(res["push0"]["pre"]["probe"])
    probe_sep = {l: res["push0"]["pre"]["probe"][l]["score"] - res["push1"]["pre"]["probe"][l]["score"] for l in layers}
    probe_opposite = [l for l in layers if res["push0"]["pre"]["probe"][l]["score"] > 0 > res["push1"]["pre"]["probe"][l]["score"]]
    pairs = []
    for c in (0, 1):
        b0, b1 = res["push0"][f"post{c}"]["behaviour"], res["push1"][f"post{c}"]["behaviour"]
        conv = sense_of(b0) == c and sense_of(b1) == c and all(abs(x["margin"] - y["margin"]) <= CONVERGE for x, y in zip(b0, b1))
        pairs.append(early and conv)
    if "preN" in res["push0"]:
        n0, n1 = res["push0"]["preN"], res["push1"]["preN"]
        neutral_beh = sense_of(n0["behaviour"]) == 0 and sense_of(n1["behaviour"]) == 1
        neutral_probe = [l for l in layers if n0["probe"][l]["score"] > 0 > n1["probe"][l]["score"]]
        neutral_probe_sep = {l: n0["probe"][l]["score"] - n1["probe"][l]["score"] for l in layers}
        clean_neutral_sep = None
    else:
        neutral_beh, neutral_probe, neutral_probe_sep = None, [], {}
    post_probe_sep = mean([res["push0"][f"post{c}"]["probe"][l]["score"] - res["push1"][f"post{c}"]["probe"][l]["score"] for c in (0, 1) for l in layers])
    by_config[(a, b, kind, alpha)].append({"word": word, "early": early, "sep": sep, "norm_shift": norm_shift,
                                           "probe_sep": probe_sep, "probe_opposite": probe_opposite, "pairs": pairs,
                                           "post_probe_sep": post_probe_sep, "neutral_beh": neutral_beh,
                                           "neutral_probe": neutral_probe, "neutral_probe_sep": neutral_probe_sep,
                                           "both_early": early and neutral_beh})

print(f"sham arms differing from clean: {sham_inexact}")
print("clean pre-clue sense by family (None = ambiguous by the rule), margins q0/q1:")
print({w: v for w, v in sorted(clean_pre_sense.items())})
print()
print("layers     kind    alpha  fams  early  pairs/2F  sep(nats)  norm_shift  probe_sep@mid  probe_opp_any  post_probe_sep")
for (a, b, kind, alpha), fs in sorted(by_config.items()):
    mid = sorted(fs[0]["probe_sep"])[len(fs[0]["probe_sep"]) // 2]
    print(f"{a:2d}-{b:2d}  {kind:8s} {alpha:4.1f}  {len(fs):4d}  {sum(f['early'] for f in fs):5d}  "
          f"{sum(sum(f['pairs']) for f in fs):4d}/{2*len(fs):<3d}  {mean([f['sep'] for f in fs]):9.2f}  "
          f"{mean([f['norm_shift'] for f in fs]):10.2f}  {mean([f['probe_sep'][mid] for f in fs]):13.3f}  "
          f"{sum(bool(f['probe_opposite']) for f in fs):13d}  {mean([f['post_probe_sep'] for f in fs]):14.3f}")
hits = [(k, f["word"], f["pairs"]) for k, fs in by_config.items() for f in fs if any(f["pairs"])]
print()
print(f"family-configurations with a qualifying pair (behaviour P4 rule): {len(hits)}")
for k, w, p in sorted(hits):
    print(" ", k, w, p)

if any(f["neutral_beh"] is not None for fs in by_config.values() for f in fs):
    print()
    print("neutral-sentence reading (prefix + neutral sentence; probe after the edited site)")
    print("layers     kind    alpha  early_pre  early_neutral  both  probe_opp_neutral(any layer)  mean_probe_sep_neutral by layer")
    for (a, b, kind, alpha), fs in sorted(by_config.items()):
        layers = sorted(fs[0]["neutral_probe_sep"], key=int)
        seps = " ".join(f"{l}:{mean([f['neutral_probe_sep'][l] for f in fs]):+.2f}" for l in layers)
        print(f"{a:2d}-{b:2d}  {kind:8s} {alpha:4.1f}  {sum(f['early'] for f in fs):9d}  {sum(bool(f['neutral_beh']) for f in fs):13d}  "
              f"{sum(bool(f['both_early']) for f in fs):4d}  {sum(bool(f['neutral_probe']) for f in fs):28d}  {seps}")
