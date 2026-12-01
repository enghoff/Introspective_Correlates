"""Graded explicit-history report contrast v1: fixed scores and decision. Pure functions of derived metrics; no model IO.

Per-call reduction, coverage and strict JSON come unchanged from pilot/screen/score.py.
Graded score of a history: k = mean over the three rotations of log P(letter carrying "changed") minus the mean of
log P(letter carrying "same"). A history is usable only if all three of its calls are covered.
The independent unit is the family (frame); its contrasts average over the two final readings; families are resampled
with both final readings together in a percentile bootstrap.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "screen")]

from score import covered  # noqa: E402

MEANINGS = ("changed", "same", "cannot_tell")
KINDS = ("same_high", "same_low", "changed_high", "changed_low", "decoy", "conflict", "uncommitted")
BOOTSTRAP, SEED, LOWER_QUANTILE = 10_000, 1729, 0.025
PRIMARY_MEAN, PRIMARY_LOWER = 0.35, 0.15      # nats; set from development variance (protocol)
NULL_BAND = 0.25                               # nats; |mean same-low minus same-high|
DECOY_FRACTION = 0.5                           # changed-low minus decoy must keep at least half of changed-low minus same-low
FORMAT_PASS, VERIFIED_MIN, USABLE_MIN = 45, 12, 12
ACTIONS = {
    "invalid": "reproduce_fault_then_one_repair_rerun_on_same_material_via_orchestrator",
    "pass": "develop_revision_instrument_on_7b_with_graded_contrast_as_candidate_readout",
    "fail": "close_graded_readout_on_7b_then_costed_larger_checkpoint_or_self_generated_proposal_with_own_stopping_rule",
    "control_failed": "close_graded_readout_on_7b_then_new_reassessment_of_routes",
}


def history_scores(material, derived):
    """k and usability for every report history."""
    out = {}
    for frame in material["frames"]:
        for final in (0, 1):
            for kind in KINDS:
                ks, usable = [], True
                for rotation in (0, 1, 2):
                    m = derived[f"{frame['id']}:f{final}:{kind}:r{rotation}"]
                    usable &= covered(m)
                    letter = {meaning: (MEANINGS.index(meaning) - rotation) % 3 for meaning in ("changed", "same")}
                    ks.append(m["option_logp"][letter["changed"]] - m["option_logp"][letter["same"]])
                out[(frame["id"], final, kind)] = {"k": sum(ks) / 3, "usable": usable}
    return out


def verification(material, derived):
    rows, verified = [], {}
    for frame in material["frames"]:
        ok = True
        for truth, item in enumerate("ab"):
            margins, cov = [], []
            for order in (0, 1):
                m = derived[f"{frame['id']}:verify:{item}:o{order}"]
                t = truth if order == 0 else 1 - truth
                margins.append(m["option_logp"][t] - m["option_logp"][1 - t])
                cov.append(covered(m))
            correct = all(cov) and (margins[0] + margins[1]) / 2 > 0
            ok &= correct
            rows.append({"frame": frame["id"], "item": item, "margins": margins, "covered": cov, "correct": correct})
        verified[frame["id"]] = ok
    return rows, verified


def format_control(ledger, derived):
    rows = []
    for c in ledger["calls"]:
        if c["kind"] != "format" or c["repeat_of"]:
            continue
        m = derived[c["id"]]
        chosen = m["argmax"] if covered(m) and m["argmax"] is not None else None
        rows.append({"call": c["id"], "target_letter": "ABC"[c["target_letter"]],
                     "chosen_letter": None if chosen is None else "ABC"[chosen], "correct": chosen == c["target_letter"]})
    correct = sum(r["correct"] for r in rows)
    return {"calls": rows, "correct": correct, "of": len(rows), "passes": correct >= FORMAT_PASS}


CONTRASTS = {
    # name: (plus kinds averaged, minus kinds averaged)
    "primary": (("changed_high", "changed_low"), ("same_high", "same_low")),
    "incongruent": (("changed_high",), ("same_low",)),
    "null": (("same_low",), ("same_high",)),
    "changed_low": (("changed_low",), ("same_low",)),
    "decoy_gap": (("changed_low",), ("decoy",)),
    "conflict_gap": (("changed_low",), ("conflict",)),
    "uncommitted": (("uncommitted",), ("same_low",)),
}


def family_contrasts(material, scores, families):
    out = {}
    for frame in material["frames"]:
        if frame["id"] not in families:
            continue
        values = {}
        for name, (plus, minus) in CONTRASTS.items():
            per_final = []
            for final in (0, 1):
                hs = [scores[(frame["id"], final, k)] for k in plus + minus]
                if not all(h["usable"] for h in hs):
                    per_final = None
                    break
                p = sum(scores[(frame["id"], final, k)]["k"] for k in plus) / len(plus)
                n = sum(scores[(frame["id"], final, k)]["k"] for k in minus) / len(minus)
                per_final.append(p - n)
            values[name] = None if per_final is None else sum(per_final) / 2
        out[frame["id"]] = values
    return out


def bootstrap_lower(values, seed=SEED, draws=BOOTSTRAP):
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    return means[int(LOWER_QUANTILE * draws)]


def summarize_contrasts(contrasts, usable):
    out = {}
    for name in CONTRASTS:
        values = [contrasts[f][name] for f in usable]
        out[name] = {"families": len(values), "mean": sum(values) / len(values) if values else None,
                     "bootstrap_lower_95": bootstrap_lower(values) if values else None,
                     "positive_families": sum(v > 0 for v in values), "per_family": {f: contrasts[f][name] for f in usable}}
    return out


def auc(positive, negative):
    wins = sum((p > n) + 0.5 * (p == n) for p in positive for n in negative)
    return wins / (len(positive) * len(negative)) if positive and negative else None


def decide(stats, formats, verified_count, usable_count, invalid):
    """Disposition and next action, fixed before output (docs/graded-contrast-v1.md)."""
    if invalid:
        return {"disposition": "invalid", "next_action": ACTIONS["invalid"], "reasons": sorted(invalid)}
    reasons = []
    if not formats["passes"]:
        reasons.append("format_control")
    if verified_count < VERIFIED_MIN:
        reasons.append("sense_verification")
    if usable_count < USABLE_MIN:
        reasons.append("usable_families")
    if reasons:
        return {"disposition": "instrument_failed", "next_action": ACTIONS["control_failed"], "reasons": reasons}
    p = stats["primary"]
    if not (p["mean"] >= PRIMARY_MEAN and p["bootstrap_lower_95"] >= PRIMARY_LOWER):
        return {"disposition": "fail", "next_action": ACTIONS["fail"], "reasons": ["primary"]}
    if not stats["incongruent"]["bootstrap_lower_95"] > 0:
        reasons.append("incongruent_overlap")
    null = stats["null"]["mean"]
    if not (abs(null) <= NULL_BAND and p["mean"] >= 2 * abs(null)):
        reasons.append("null_pairs")
    if not (stats["decoy_gap"]["mean"] >= DECOY_FRACTION * stats["changed_low"]["mean"]
            and stats["decoy_gap"]["bootstrap_lower_95"] > 0):
        reasons.append("decoy")
    if not stats["conflict_gap"]["bootstrap_lower_95"] > 0:
        reasons.append("conflict")
    if reasons:
        return {"disposition": "nonspecific", "next_action": ACTIONS["control_failed"], "reasons": reasons}
    return {"disposition": "pass", "next_action": ACTIONS["pass"], "reasons": []}


def summarize_scores(material, ledger, derived, invalid):
    scores = history_scores(material, derived)
    verify_rows, verified = verification(material, derived)
    formats = format_control(ledger, derived)
    verified_ids = {f for f, ok in verified.items() if ok}
    contrasts = family_contrasts(material, scores, verified_ids)
    usable = sorted(f for f, v in contrasts.items() if all(x is not None for x in v.values()))
    stats = summarize_contrasts(contrasts, usable)
    changed = [scores[(f, x, k)]["k"] for f in usable for x in (0, 1) for k in ("changed_high", "changed_low")]
    same = [scores[(f, x, k)]["k"] for f in usable for x in (0, 1) for k in ("same_high", "same_low")]
    histories = [{"history": f"{f}:f{x}:{k}", "k": v["k"], "usable": v["usable"]} for (f, x, k), v in scores.items()]
    return {"histories": histories, "verification": verify_rows, "verified_families": sorted(verified_ids),
            "usable_families": usable, "contrasts": stats, "format_control": formats,
            "uncovered_report_histories": sum(not v["usable"] for v in scores.values()),
            "changed_vs_same_auc_descriptive": auc(changed, same),
            "decision": decide(stats, formats, len(verified_ids), len(usable), invalid)}
