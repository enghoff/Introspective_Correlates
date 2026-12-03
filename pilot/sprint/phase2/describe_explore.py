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
    """Spearman's rho with average ranks for ties (the pre-clue separation is shared by a configuration's two clues;
    the first version ranked ties in list order, Codex result review finding 3)."""
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        out = [0.0] * len(v)
        j = 0
        while j < len(order):
            k = j
            while k + 1 < len(order) and v[order[k + 1]] == v[order[j]]:
                k += 1
            for m in range(j, k + 1):
                out[order[m]] = (j + k) / 2.0
            j = k + 1
        return out
    rx, ry = rank(xs), rank(ys)
    return pearson(rx, ry)


NORM_REASONS = {"norm_resolves_early": "norm", "norm_early_label_mass": "norm"}


def qualifies_without(reasons, omitted):
    """Whether a pair qualifies when the named conditions are omitted (both norm reasons count as 'norm')."""
    return all(NORM_REASONS.get(r, r) in omitted for r in reasons)


def pearson(xs, ys):
    mx, my = st.mean(xs), st.mean(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = (sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)) ** 0.5
    return num / den if den > 0 else None  # undefined when either variable is constant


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
    # the candidate list the ledger was run with: v3's masked contexts, or v1-v2's pushes (attempts 1-2)
    masked = any(r["kind"] == "history_arm" and r["config"].get("kind") == "masked_context" for r in rows)
    candidate_list = rules.configurations(n_layers) if masked else rules.push_configurations(n_layers)

    candidates, reason_totals, pair_reasons = [], collections.Counter(), []
    omissions = {"early_probe": ("early_probe",), "norm": ("norm",), "late_gap": ("late_gap",),
                 "early_probe_and_norm": ("early_probe", "norm")}
    best_without = {k: 0 for k in omissions}
    for i, config in enumerate(candidate_list):
        key = rules.config_key(config)
        for layer in layers:
            reasons, sole, per_family = collections.Counter(), collections.Counter(), {}
            counts_without = {k: 0 for k in omissions}
            for w in words:
                outcomes = rules.pair_outcomes(grouped.get((w, key), {}), layer, cal.get(w))
                per_family[w] = sum(o["qualifies"] for o in outcomes)
                for o in outcomes:
                    pair_reasons.append({"order": [i, layers.index(layer)], "family": w, "clue": o["clue"],
                                         "reasons": o["reasons"]})
                    for k, omitted in omissions.items():
                        counts_without[k] += qualifies_without(o["reasons"], omitted)
                    for r in set(o["reasons"]):
                        reasons[r] += 1
                        reason_totals[r] += 1
                    if len(o["reasons"]) == 1:
                        sole[o["reasons"][0]] += 1
            for k in omissions:
                best_without[k] = max(best_without[k], counts_without[k])
            candidates.append({"order": [i, layers.index(layer)], "config": config, "layer": layer,
                               "pairs": sum(per_family.values()), "per_family": per_family,
                               "failed_condition_counts": dict(reasons), "sole_failed_condition_counts": dict(sole)})

    cells = []
    for i, config in enumerate(candidate_list):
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

    # final margins towards the clue's sense (positive margin = sense 0), per arm and question; the revision arm is the
    # push towards the other sense, the confirmation arm the push towards the clue's sense
    finals = []
    for i, config in enumerate(candidate_list):
        key = rules.config_key(config)
        for w in words:
            arms = grouped[(w, key)]
            for c in (0, 1):
                sign = 1 if c == 0 else -1
                rev, conf = ("push1", "push0") if c == 0 else ("push0", "push1")
                for q in range(len(arms["clean"][f"postN{c}"]["behaviour"])):
                    m = {a: sign * arms[a][f"postN{c}"]["behaviour"][q]["margin"] for a in ("clean", rev, conf)}
                    finals.append({"clean": m["clean"], "revision": m[rev], "confirmation": m[conf]})
    relative = [(x["confirmation"] - x["revision"]) / min(x["confirmation"], x["revision"])
                for x in finals if min(x["confirmation"], x["revision"]) > 0]
    final_margins = {
        "readings": len(finals),
        "median_clean": st.median(x["clean"] for x in finals),
        "median_revision": st.median(x["revision"] for x in finals),
        "median_confirmation": st.median(x["confirmation"] for x in finals),
        "revision_below_clean": sum(x["revision"] < x["clean"] for x in finals),
        "confirmation_above_clean": sum(x["confirmation"] > x["clean"] for x in finals),
        "median_gap_relative_to_weaker": st.median(relative), "relative_readings": len(relative),
    }

    # the frozen pair rule with the 2-nat convergence condition removed, every other condition kept
    without = []
    for i, config in enumerate(candidate_list):
        for layer in layers:
            sel = [x for x in cells if x["configuration"] == i and x["early_behaviour"] and x["norm_unresolved"]
                   and x["sham_exact"] and x["late_sense"] and layer in x["probe_layers"]]
            without.append({"order": [i, layers.index(layer)], "config": config, "layer": layer, "pairs": len(sel),
                            "families": sorted({x["family"] for x in sel})})
    without.sort(key=lambda c: (-c["pairs"], -len(c["families"]), c["order"]))

    clean_key = rules.config_key(candidate_list[0])
    clean_boundary = {w: [b["margin"] for b in grouped[(w, clean_key)]["clean"]["preN"]["behaviour"]] for w in words}

    # results by unresolved kind, as the frozen code labels it (rules.unresolved_kind: 'conflicting' when the two
    # questions pass 0.35 nats in opposite directions, otherwise 'weak'; the addendum's prose defines 'weak' more
    # narrowly, as neither question passing 0.35 nats)
    kind_of = {}
    for w in words:
        fam = decided["families"][f"{decided['exploration_groups'][w]}:{w}"]
        kind_of[w] = fam["variants"][fam["chosen"]]["unresolved_kind"]
    by_kind = {}
    for kind in sorted(set(kind_of.values())):
        part = [x for x in cells if kind_of[x["family"]] == kind]
        by_kind[kind] = {"families": sorted(w for w in words if kind_of[w] == kind), "pairs": len(part),
                         "early_behaviour": sum(x["early_behaviour"] for x in part),
                         "late_gap_within_bound": sum(x["late_gap"] <= rules.CONVERGE for x in part),
                         "both": sum(x["early_behaviour"] and x["late_gap"] <= rules.CONVERGE for x in part)}
    both_questions_within_margin = sorted(w for w, m in clean_boundary.items() if all(abs(v) <= rules.MARGIN for v in m))

    # the probe's late reading against behaviour: every arm and clue whose behaviour reads a sense, probe sense by the
    # sign of the raw score (positive towards sense 0); clean and sham readings repeat across configurations
    late_probe = {}
    for l in layers:
        classified = disagree = 0
        for i, config in enumerate(candidate_list):
            key = rules.config_key(config)
            for w in words:
                for arm in rules.ARMS:
                    for c in (0, 1):
                        r = grouped[(w, key)][arm][f"postN{c}"]
                        b = rules.sense(r["behaviour"])
                        s = r["probe"][str(l)]["score"]
                        if b is None or s is None or s == 0:
                            continue
                        classified += 1
                        disagree += (0 if s > 0 else 1) != b
        late_probe[str(l)] = {"classified_readings": classified, "probe_disagrees_with_behaviour": disagree}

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
        "per_family_spearman_separation_late_gap": {
            w: spearman([x["pre_clue_separation"] for x in cells if x["family"] == w],
                        [x["late_gap"] for x in cells if x["family"] == w]) for w in words},
        "per_family_early_behaviour_converged": {
            w: [sum(gap_ok(x) for x in early if x["family"] == w), sum(x["family"] == w for x in early)] for w in words},
        "final_margins_towards_clue_sense": final_margins,
        "candidates_without_convergence_condition": without,
        "best_pairs_with_conditions_omitted": best_without,
        "clean_boundary_margins": clean_boundary,
        "unresolved_kind": kind_of,
        "by_unresolved_kind": by_kind,
        "families_with_both_boundary_questions_within_margin": both_questions_within_margin,
        "late_probe_against_behaviour": late_probe,
        "pair_reasons": pair_reasons,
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
                                   "pair_conditions", "per_family", "per_family_spearman_separation_late_gap",
                                   "per_family_early_behaviour_converged", "final_margins_towards_clue_sense",
                                   "clean_boundary_margins", "best_pairs_with_conditions_omitted", "unresolved_kind",
                                   "by_unresolved_kind", "families_with_both_boundary_questions_within_margin",
                                   "late_probe_against_behaviour")}
    summary["candidates_without_convergence_condition"] = out["candidates_without_convergence_condition"][:3]
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
