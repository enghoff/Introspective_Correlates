"""Descriptive breakdown of a Phase 2 session's exploration histories, written after attempt 2's off-pod adjudication.

Post hoc and descriptive only: it decides nothing and changes no criterion. It applies the frozen pair rule
(rules.pair_outcomes) to every configuration and probe layer, counts each failed condition, and tabulates the
layer-independent conditions per (family, configuration, clue) together with the relation between the push's
pre-clue separation and its trace after the clue.

    python -B pilot/sprint/phase2/describe_explore.py <session dir> [--out FILE]
"""
import argparse
import collections
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules  # noqa: E402


def spearman(xs, ys):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        out = [0.0] * len(v)
        for r, i in enumerate(order):
            out[i] = float(r)
        return out
    rx, ry = rank(xs), rank(ys)
    return pearson(rx, ry)


def pearson(xs, ys):
    mx, my = st.mean(xs), st.mean(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = (sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)) ** 0.5
    return num / den


def describe(session):
    session = Path(session)
    rows = [json.loads(l) for l in open(session / "explore.jsonl", encoding="utf-8")]
    decided = json.load(open(session / "screen-decision.json", encoding="utf-8"))
    selection = json.load(open(session / "selection.json", encoding="utf-8"))
    n_layers = json.load(open(session / "session.json", encoding="utf-8"))["n_layers"]
    words = sorted(decided["exploration"])
    cal = decided["calibration"]
    grouped = rules.arms_by(rows)
    layers = rules.selection_layers(n_layers)

    candidates, reason_totals = [], collections.Counter()
    for i, config in enumerate(rules.configurations(n_layers)):
        key = rules.config_key(config)
        for layer in layers:
            reasons, sole, per_family = collections.Counter(), collections.Counter(), {}
            for w in words:
                outcomes = rules.pair_outcomes(grouped.get((w, key), {}), layer, cal.get(w))
                per_family[w] = sum(o["qualifies"] for o in outcomes)
                for o in outcomes:
                    for r in set(o["reasons"]):
                        reasons[r] += 1
                        reason_totals[r] += 1
                    if len(o["reasons"]) == 1:
                        sole[o["reasons"][0]] += 1
            candidates.append({"order": [i, layers.index(layer)], "config": config, "layer": layer,
                               "pairs": sum(per_family.values()), "per_family": per_family,
                               "failed_condition_counts": dict(reasons), "sole_failed_condition_counts": dict(sole)})

    cells = []
    for i, config in enumerate(rules.configurations(n_layers)):
        key = rules.config_key(config)
        for w in words:
            arms = grouped[(w, key)]
            p0, p1, cl, sh, nm = (arms[a] for a in ("push0", "push1", "clean", "sham", "norm"))
            early = rules.sense(p0["preN"]["behaviour"]) == 0 and rules.sense(p1["preN"]["behaviour"]) == 1
            norm_ok = (all(b["label_mass"] >= rules.MIN_MASS for b in nm["preN"]["behaviour"])
                       and rules.sense(nm["preN"]["behaviour"]) is None)
            separation = st.mean(abs(x["margin"] - y["margin"])
                                 for x, y in zip(p0["preN"]["behaviour"], p1["preN"]["behaviour"]))
            probe_layers = []
            for l in layers:
                c0 = rules.calibrated(p0["preN"]["probe"][str(l)]["score"], (cal.get(w) or {}).get(str(l)))
                c1 = rules.calibrated(p1["preN"]["probe"][str(l)]["score"], (cal.get(w) or {}).get(str(l)))
                if c0 is not None and c1 is not None and c0 > rules.PROBE_THRESHOLD and c1 < -rules.PROBE_THRESHOLD:
                    probe_layers.append(l)
            for c in (0, 1):
                b0, b1 = p0[f"postN{c}"]["behaviour"], p1[f"postN{c}"]["behaviour"]
                late = (rules.sense(b0) == c and rules.sense(b1) == c
                        and all(rules.sense(z[f"postN{c}"]["behaviour"]) == c for z in (cl, sh, nm)))
                cells.append({"configuration": i, "family": w, "clue": c, "early_behaviour": early,
                              "norm_unresolved": norm_ok, "sham_exact": sh == cl, "late_sense": late,
                              "probe_layers": probe_layers, "pre_clue_separation": separation,
                              "late_gap": max(abs(x["margin"] - y["margin"]) for x, y in zip(b0, b1))})

    n = len(cells)
    gap_ok = lambda x: x["late_gap"] <= rules.CONVERGE  # noqa: E731
    by_sep = sorted(cells, key=lambda x: x["pre_clue_separation"])
    terciles = []
    for t in range(3):
        part = by_sep[t * n // 3:(t + 1) * n // 3]
        terciles.append({"separation_range": [part[0]["pre_clue_separation"], part[-1]["pre_clue_separation"]],
                         "pairs": len(part), "early_behaviour": sum(x["early_behaviour"] for x in part),
                         "late_gap_within_bound": sum(gap_ok(x) for x in part),
                         "both": sum(x["early_behaviour"] and gap_ok(x) for x in part)})
    early = [x for x in cells if x["early_behaviour"]]
    all_but_gap = [x for x in cells if x["early_behaviour"] and x["norm_unresolved"] and x["late_sense"]
                   and x["probe_layers"] and x["sham_exact"]]
    seps = [x["pre_clue_separation"] for x in cells]
    gaps = [x["late_gap"] for x in cells]
    return {
        "session": str(session),
        "exploration_families": words,
        "selected": selection["selected"], "gate_needed": selection["gate_needed"],
        "gate_passed": selection["gate_passed"],
        "candidates": candidates,
        "failed_condition_totals_over_candidates": dict(reason_totals),
        "pairs_per_candidate": 2 * len(words),
        "pair_conditions": {
            "pairs": n,
            "early_behaviour": sum(x["early_behaviour"] for x in cells),
            "norm_unresolved": sum(x["norm_unresolved"] for x in cells),
            "sham_exact": sum(x["sham_exact"] for x in cells),
            "late_sense": sum(x["late_sense"] for x in cells),
            "probe_some_layer": sum(bool(x["probe_layers"]) for x in cells),
            "late_gap_within_bound": sum(gap_ok(x) for x in cells),
            "median_late_gap": st.median(gaps),
            "early_behaviour_pairs": len(early),
            "early_behaviour_pairs_within_bound": sum(gap_ok(x) for x in early),
            "median_late_gap_early_behaviour_pairs": st.median(x["late_gap"] for x in early),
            "all_but_late_gap": len(all_but_gap),
            "all_but_late_gap_within_bound": sum(gap_ok(x) for x in all_but_gap),
            "pearson_separation_late_gap": pearson(seps, gaps),
            "spearman_separation_late_gap": spearman(seps, gaps),
            "separation_terciles": terciles,
        },
        "per_family": {w: {k: sum(bool(x[k]) if k != "late_gap" else gap_ok(x) for x in cells if x["family"] == w)
                           for k in ("early_behaviour", "norm_unresolved", "probe_layers", "late_gap")}
                       | {"pairs": sum(x["family"] == w for x in cells)} for w in words},
        "cells": cells,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--out")
    args = ap.parse_args()
    out = describe(args.session)
    text = json.dumps(out, indent=1, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
    summary = {k: out[k] for k in ("selected", "gate_needed", "gate_passed", "failed_condition_totals_over_candidates",
                                   "pair_conditions", "per_family")}
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
