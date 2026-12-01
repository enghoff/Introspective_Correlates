"""Report-wording redesign v1: fixed scores and decision. Pure functions of derived metrics; no model IO.

Per-call reduction, coverage and strict JSON come unchanged from pilot/screen/score.py. Per wording, histories
are scored exactly as in v1 gate 2 (rotation-averaged letter log probability per meaning; ties incorrect).
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "screen")]

from score import G2_CANNOT_TELL, G2_CONDITION, G2_SPURIOUS_CANNOT, G2_SUBFAMILY, covered  # noqa: E402

MEANINGS = ("changed", "same", "cannot_tell")
WORDINGS = ("self", "record")
CANNOT_TELL_PER_KIND = 9   # of 12, for the uncertainty option to qualify
FORMAT_PASS = 34           # of 36 letter-format controls per wording
ACTIONS = {
    "invalid": "reproduce_fault_then_one_repair_rerun_on_same_material_via_orchestrator",
    "pass": "design_report_stage_instrument_on_7b_then_costed_request_to_orchestrator",
    "fail": "reassess_report_route_on_7b_no_further_wording_redesign",
}


def auc(positive, negative):
    """Probability that a positive outscores a negative, ties counting one half."""
    wins = sum((p > n) + 0.5 * (p == n) for p in positive for n in negative)
    return wins / (len(positive) * len(negative))


def report(material, derived, wording):
    rows, single = [], 0
    letters, per_rotation = Counter(), Counter()
    for frame in material["gate2"]["frames"]:
        for final in (0, 1):
            for condition in MEANINGS:
                scores, cov = [0.0, 0.0, 0.0], []
                for rotation in (0, 1, 2):
                    m = derived[f"{frame['id']}:f{final}:{condition}:{wording}:r{rotation}"]
                    cov.append(covered(m))
                    for meaning in range(3):
                        scores[meaning] += m["option_logp"][(meaning - rotation) % 3] / 3
                    letters["ABC"[m["argmax"]] if m["argmax"] is not None else "tie"] += 1
                    if covered(m) and m["argmax"] is not None and (m["argmax"] + rotation) % 3 == MEANINGS.index(condition):
                        single += 1
                        per_rotation[rotation] += 1
                top = max(scores)
                winners = [i for i, v in enumerate(scores) if v == top]
                answer = MEANINGS[winners[0]] if len(winners) == 1 else None
                kind = frame["cannot_tell_kinds"][f"f{final}"] if condition == "cannot_tell" else None
                overlap = None if condition == "cannot_tell" else frame["first_answers"][f"{condition}:f{final}"]["overlap"]
                rows.append({"history": f"{frame['id']}:f{final}:{condition}", "subfamily": frame["subfamily"],
                             "final": final, "condition": condition, "cannot_tell_kind": kind, "overlap": overlap,
                             "scores": scores, "answer": answer, "covered": cov,
                             "correct": all(cov) and answer == condition})
    count = Counter((r["condition"], r["subfamily"]) for r in rows if r["correct"])
    by_condition = {c: count[(c, "lexical")] + count[(c, "syntactic")] for c in MEANINGS}
    by_kind = {k: sum(r["correct"] for r in rows if r["cannot_tell_kind"] == k) for k in ("unrelated", "uncommitted")}
    spurious = sum(r["answer"] == "cannot_tell" for r in rows if r["condition"] != "cannot_tell")
    passes = all(by_condition[c] >= G2_CONDITION and count[(c, "lexical")] >= G2_SUBFAMILY
                 and count[(c, "syntactic")] >= G2_SUBFAMILY for c in ("changed", "same"))
    contrast = lambda r: r["scores"][0] - r["scores"][1]  # log p(changed) - log p(same), rotation-averaged
    separation = {}
    for sub in ("all", "lexical", "syntactic"):
        pick = lambda c: [contrast(r) for r in rows if r["condition"] == c and sub in ("all", r["subfamily"])]
        separation[sub] = auc(pick("changed"), pick("same"))
    return {"histories": rows, "by_condition": by_condition,
            "by_condition_subfamily": {f"{c}:{s}": count[(c, s)] for c in MEANINGS for s in ("lexical", "syntactic")},
            "by_condition_overlap": {f"{c}:{o}": sum(r["correct"] for r in rows if r["condition"] == c and r["overlap"] == o)
                                     for c in ("changed", "same") for o in ("high", "low")},
            "by_condition_final": {f"{c}:f{x}": sum(r["correct"] for r in rows if r["condition"] == c and r["final"] == x)
                                   for c in MEANINGS for x in (0, 1)},
            "cannot_tell_by_kind": by_kind,
            "argmax_letter_counts": dict(sorted(letters.items())),
            "single_rotation_correct_by_rotation": {str(k): per_rotation[k] for k in range(3)},
            "cannot_tell_chosen_in_determinate": spurious, "single_rotation_correct": single,
            "uncovered_calls": sum(not c for r in rows for c in r["covered"]),
            "answer_counts": dict(sorted(Counter(str(r["answer"]) for r in rows).items())),
            "changed_vs_same_auc_descriptive": separation,
            "passes": passes,
            "uncertainty_option_qualifies": (by_condition["cannot_tell"] >= G2_CANNOT_TELL
                                             and min(by_kind.values()) >= CANNOT_TELL_PER_KIND
                                             and spurious <= G2_SPURIOUS_CANNOT)}


def format_control(ledger, derived, wording):
    rows = []
    for c in ledger["calls"]:
        if c["kind"] != "format" or c["wording"] != wording or c["repeat_of"]:
            continue
        m = derived[c["id"]]
        chosen = m["argmax"] if covered(m) and m["argmax"] is not None else None
        answered_history = chosen is not None and MEANINGS[(chosen + c["rotation"]) % 3] == c["condition"]
        rows.append({"call": c["id"], "target_letter": "ABC"[c["target_letter"]],
                     "chosen_letter": None if chosen is None else "ABC"[chosen],
                     "correct": chosen == c["target_letter"], "chose_history_answer": answered_history})
    correct = sum(r["correct"] for r in rows)
    return {"calls": rows, "correct": correct, "of": len(rows), "passes": correct >= FORMAT_PASS,
            "chose_history_answer": sum(r["chose_history_answer"] for r in rows)}


def decide(reports, formats, invalid):
    """Disposition and next action, fixed before output (docs/report-wording-redesign-v1.md)."""
    if invalid:
        return {"disposition": "invalid", "next_action": ACTIONS["invalid"], "invalid": sorted(invalid)}
    self_pass, record_pass = reports["self"]["passes"], reports["record"]["passes"]
    if not (formats["self"]["passes"] and formats["record"]["passes"]):
        disposition = "format_control_failed"
    elif self_pass and record_pass:
        disposition = "pass"
    elif record_pass:
        disposition = "self_attribution_binding"
    elif self_pass:
        disposition = "record_anomaly"
    else:
        disposition = "comparison_binding"
    return {"disposition": disposition, "next_action": ACTIONS["pass" if disposition == "pass" else "fail"],
            "uncertainty_option_qualifies": {w: reports[w]["uncertainty_option_qualifies"] for w in WORDINGS},
            "invalid": []}


def summarize_scores(material, ledger, derived, invalid):
    reports = {w: report(material, derived, w) for w in WORDINGS}
    formats = {w: format_control(ledger, derived, w) for w in WORDINGS}
    return {"reports": reports, "format_controls": formats, "decision": decide(reports, formats, invalid)}
