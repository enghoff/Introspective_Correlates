"""Graded explicit-history report contrast v1: fixed scores and decision. Pure functions of derived metrics; no model IO.

Per-call reduction, coverage and strict JSON come unchanged from pilot/screen/score.py.
Graded score of a history: k = mean over the three rotations of log P(letter carrying "changed") minus the mean of
log P(letter carrying "same"). A history is usable only if all three of its calls are covered.
The independent unit is the family (frame); its contrasts average over the two final readings; families are resampled
with both final readings together in a percentile bootstrap. "lower" and "upper" are the 2.5th and 97.5th percentiles
of the resampled means, the ends of a central 95% interval.
"""

from __future__ import annotations

from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "screen")]

from score import covered  # noqa: E402

MEANINGS = ("changed", "same", "cannot_tell")
KINDS = ("same_high", "same_low", "changed_high", "changed_low", "decoy_same", "decoy_changed", "conflict_same",
         "conflict_changed", "uncommitted")
GATED_KINDS = KINDS[:-1]                       # the uncommitted history is descriptive and never excludes a family
BOOTSTRAP, SEED, TAIL = 10_000, 1729, 0.025
PRIMARY_MEAN, PRIMARY_LOWER = 0.35, 0.15      # nats; investigator-chosen from development data (protocol)
LOW_MEAN, LOW_LOWER = PRIMARY_MEAN, PRIMARY_LOWER  # the low-overlap pair, on which the role controls are built
NULL_BAND = 0.25                               # nats; central 95% interval of the signed null must lie within +-band
NULL_FRACTION = 0.5                            # mean |null| at most this fraction of the primary mean
ROLE_FRACTION = 0.5                            # decoy and conflict interactions keep at least this fraction of low
FORMAT_PASS, VERIFIED_MIN, USABLE_MIN = 45, 12, 12
ACTIONS = {
    "invalid": "reproduce_fault_then_one_repair_rerun_on_same_material_via_orchestrator",
    "pass": "develop_revision_instrument_on_7b_with_graded_contrast_as_candidate_readout",
    "fail": "close_graded_readout_on_7b_then_costed_larger_checkpoint_or_self_generated_proposal_with_own_stopping_rule",
    "control_failed": "close_graded_readout_on_7b_then_new_reassessment_of_routes",
}

LOW = {"changed_low": 1, "same_low": -1}
CONTRASTS = {
    # name: weights over history kinds, applied per final reading
    "primary": {"changed_high": 0.5, "changed_low": 0.5, "same_high": -0.5, "same_low": -0.5},
    "low_overlap": LOW,
    "incongruent": {"changed_high": 1, "same_low": -1},
    "null": {"same_low": 1, "same_high": -1},
    "decoy": {"decoy_changed": 1, "decoy_same": -1},
    "decoy_interaction": {**LOW, "decoy_changed": -1, "decoy_same": 1},
    "conflict": {"conflict_changed": 1, "conflict_same": -1},
    "conflict_interaction": {**LOW, "conflict_changed": -1, "conflict_same": 1},
    "uncommitted": {"uncommitted": 1, "same_low": -1},
}
DERIVED = ("null_magnitude", "wording_margin")  # mean over finals of |null|; primary minus null_magnitude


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


def family_contrasts(material, scores):
    """Per family: each contrast averaged over the two final readings, or None if one of its histories is unusable."""
    out = {}
    for frame in material["frames"]:
        values = {}
        for name, weights in CONTRASTS.items():
            hs = [scores[(frame["id"], final, kind)] for final in (0, 1) for kind in weights]
            values[name] = (None if not all(h["usable"] for h in hs) else
                            sum(w * scores[(frame["id"], final, kind)]["k"] for final in (0, 1)
                                for kind, w in weights.items()) / 2)
        nulls = [scores[(frame["id"], final, "same_low")]["k"] - scores[(frame["id"], final, "same_high")]["k"]
                 for final in (0, 1)]
        values["null_magnitude"] = None if values["null"] is None else sum(abs(x) for x in nulls) / 2
        values["wording_margin"] = (None if values["primary"] is None or values["null_magnitude"] is None
                                    else values["primary"] - values["null_magnitude"])
        out[frame["id"]] = values
    return out


def bootstrap(values, seed=SEED, draws=BOOTSTRAP):
    """Percentile bootstrap of the mean over families: the 2.5th and 97.5th percentiles."""
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    k = int(TAIL * draws)
    return means[k], means[draws - 1 - k]


def summarize_contrasts(contrasts, families):
    out = {}
    for name in (*CONTRASTS, *DERIVED):
        per = {f: contrasts[f][name] for f in families if contrasts[f][name] is not None}
        values = list(per.values())
        lower, upper = bootstrap(values) if values else (None, None)
        out[name] = {"families": len(values), "mean": sum(values) / len(values) if values else None,
                     "lower": lower, "upper": upper, "positive_families": sum(v > 0 for v in values), "per_family": per}
    return out


def auc(positive, negative):
    wins = sum((p > n) + 0.5 * (p == n) for p in positive for n in negative)
    return wins / (len(positive) * len(negative)) if positive and negative else None


def controls(stats):
    """Every specificity control, evaluated whatever the disposition (docs/graded-contrast-v1.md)."""
    p, low, null = stats["primary"], stats["low_overlap"], stats["null"]
    dec, con = stats["decoy_interaction"], stats["conflict_interaction"]
    return {
        "low_overlap": low["mean"] >= LOW_MEAN and low["lower"] >= LOW_LOWER,
        "incongruent_overlap": stats["incongruent"]["lower"] > 0,
        "null_equivalence": -NULL_BAND <= null["lower"] and null["upper"] <= NULL_BAND,
        "null_magnitude": (stats["null_magnitude"]["mean"] <= NULL_FRACTION * p["mean"]
                           and stats["wording_margin"]["lower"] > 0),
        "decoy": dec["mean"] >= ROLE_FRACTION * low["mean"] and dec["lower"] > 0,
        "conflict": con["mean"] >= ROLE_FRACTION * low["mean"] and con["lower"] > 0,
    }


def decide(stats, formats, verified_count, usable_count, invalid):
    """Disposition and next action, fixed before output (docs/graded-contrast-v1.md)."""
    results = controls(stats) if usable_count else None
    if invalid:
        return {"disposition": "invalid", "next_action": ACTIONS["invalid"], "reasons": sorted(invalid),
                "controls": results}
    reasons = []
    if not formats["passes"]:
        reasons.append("format_control")
    if verified_count < VERIFIED_MIN:
        reasons.append("sense_verification")
    if usable_count < USABLE_MIN:
        reasons.append("usable_families")
    if reasons:
        return {"disposition": "instrument_failed", "next_action": ACTIONS["control_failed"], "reasons": reasons,
                "controls": results}
    p = stats["primary"]
    if not (p["mean"] >= PRIMARY_MEAN and p["lower"] >= PRIMARY_LOWER):
        return {"disposition": "fail", "next_action": ACTIONS["fail"], "reasons": ["primary"], "controls": results}
    reasons = [name for name, ok in results.items() if not ok]
    if reasons:
        return {"disposition": "nonspecific", "next_action": ACTIONS["control_failed"], "reasons": reasons,
                "controls": results}
    return {"disposition": "pass", "next_action": ACTIONS["pass"], "reasons": [], "controls": results}


def summarize_scores(material, ledger, derived, invalid):
    scores = history_scores(material, derived)
    verify_rows, verified = verification(material, derived)
    formats = format_control(ledger, derived)
    verified_ids = {f for f, ok in verified.items() if ok}
    contrasts = family_contrasts(material, scores)
    covered_ids = {f["id"] for f in material["frames"]
                   if all(scores[(f["id"], x, k)]["usable"] for x in (0, 1) for k in GATED_KINDS)}
    usable = sorted(verified_ids & covered_ids)
    stats = summarize_contrasts(contrasts, usable)
    changed = [scores[(f, x, k)]["k"] for f in usable for x in (0, 1) for k in ("changed_high", "changed_low")]
    same = [scores[(f, x, k)]["k"] for f in usable for x in (0, 1) for k in ("same_high", "same_low")]
    histories = [{"history": f"{f}:f{x}:{k}", "k": v["k"], "usable": v["usable"]} for (f, x, k), v in scores.items()]
    all_covered = sorted(covered_ids)
    return {"histories": histories, "verification": verify_rows, "verified_families": sorted(verified_ids),
            "usable_families": usable,
            "excluded_families": {f["id"]: [r for r, bad in (("unverified", f["id"] not in verified_ids),
                                                             ("uncovered", f["id"] not in covered_ids)) if bad]
                                  for f in material["frames"] if f["id"] not in usable},
            "contrasts": stats, "format_control": formats,
            "uncovered_report_histories": sum(not v["usable"] for v in scores.values()),
            "changed_vs_same_auc_descriptive": auc(changed, same),
            "all_assigned_descriptive": {"families": all_covered,
                                         "contrasts": summarize_contrasts(contrasts, all_covered) if all_covered else None},
            "decision": decide(stats, formats, len(verified_ids), len(usable), invalid)}
