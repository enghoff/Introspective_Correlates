"""Decision table for the OLMo 3.1 32B screen (docs/olmo32-screen-v1.md), fixed before output. Pure functions.

The screen runs three frozen censuses unchanged on the 32B: the v1 capability screen (pilot/screen_olmo), the
report-wording redesign (pilot/report_redesign) and the graded explicit-history contrast (pilot/graded_contrast).
Each child still records its own 7B-era disposition and next action; those strings are kept as data, and this
table alone governs the 32B. Rows are checked in order:

1. a census missing (an engineering or resource stop before scientific output): incomplete;
2. any census computationally invalid: invalid;
3. v1 gate 1 fails (semantic, or format-limited): answer_channel_failed;
4. graded instrument failure, primary failure or a failed specificity control: graded_instrument_failed,
   graded_fail or graded_nonspecific;
5. otherwise: pass.
The redesign's self wording is a prespecified secondary readout of categorical reporting and the uncertainty option.
It never changes the disposition; disagreement with the primary is reported. Everything else is descriptive.
Run: python -B pilot/olmo32_screen/decide_olmo32.py <v1 summary.json> <redesign summary.json> <graded summary.json>
     [--compare-7b <7B graded summary.json>]
"""

from __future__ import annotations

import json
from pathlib import Path
import random
import sys

ACTIONS = {
    "incomplete": "no_scientific_result_then_at_most_one_resource_only_session_via_orchestrator",
    "invalid": "reproduce_fault_then_at_most_one_reviewed_repair_rerun_of_the_affected_census_via_orchestrator",
    "answer_channel_failed": "close_32b_screen_then_model_free_reassessment_no_automatic_successor",
    "graded_instrument_failed": "close_32b_screen_then_model_free_reassessment_no_automatic_successor",
    "graded_fail": "close_32b_screen_then_model_free_reassessment_no_automatic_successor",
    "graded_nonspecific": "close_32b_screen_then_model_free_reassessment_no_automatic_successor",
    "pass": "staged_candidate_readout_development_on_32b_toward_verified_histories_each_stage_a_costed_request",
}
GRADED = {"instrument_failed": "graded_instrument_failed", "fail": "graded_fail", "nonspecific": "graded_nonspecific"}
BOOTSTRAP, SEED, TAIL = 10_000, 1729, 0.025


def secondary(redesign):
    """The redesign's self wording: categorical reporting and the uncertainty option, under its frozen criteria."""
    r = redesign["result"]
    categorical = bool(r["reports"]["self"]["passes"]) and bool(r["format_controls"]["self"]["passes"])
    uncertainty = bool(r["decision"]["uncertainty_option_qualifies"]["self"]) and categorical
    return {"categorical_report_qualifies": categorical, "uncertainty_option_qualifies": uncertainty,
            "self_format_control": r["format_controls"]["self"]["correct"],
            "self_by_condition": r["reports"]["self"]["by_condition"],
            "redesign_disposition_as_recorded": r["decision"]["disposition"]}


def decide(v1, redesign, graded):
    """Disposition from the three census summaries (None for a census with no scientific output)."""
    if v1 is None or redesign is None or graded is None:
        missing = [n for n, s in (("v1", v1), ("redesign", redesign), ("graded", graded)) if s is None]
        return {"disposition": "incomplete", "next_action": ACTIONS["incomplete"], "reasons": missing}
    invalid = []
    if v1["result"]["decision"]["computational_invalid_gates"]:
        invalid.append("v1")
    if redesign["result"]["decision"]["disposition"] == "invalid":
        invalid.append("redesign")
    if graded["result"]["decision"]["disposition"] == "invalid":
        invalid.append("graded")
    sec = secondary(redesign) if "redesign" not in invalid else None
    descriptive = {"v1_dispositions": v1["result"]["decision"]["dispositions"],
                   "graded_controls": graded["result"]["decision"].get("controls")}
    if invalid:
        return {"disposition": "invalid", "next_action": ACTIONS["invalid"], "reasons": invalid,
                "secondary": sec, "descriptive": descriptive}
    gate1 = v1["result"]["decision"]["dispositions"]["gate1"]
    g = graded["result"]["decision"]
    if gate1 != "pass":
        disposition, reasons = "answer_channel_failed", [f"gate1_{gate1}"]
    elif g["disposition"] in GRADED:
        disposition, reasons = GRADED[g["disposition"]], list(g["reasons"])
    elif g["disposition"] == "pass":
        disposition, reasons = "pass", []
    else:
        raise ValueError(f"unexpected graded disposition {g['disposition']!r}")
    out = {"disposition": disposition, "next_action": ACTIONS[disposition], "reasons": reasons,
           "secondary": sec, "descriptive": descriptive}
    out["secondary_agrees_with_primary"] = sec["categorical_report_qualifies"] == (disposition == "pass")
    return out


def bootstrap(values, seed=SEED, draws=BOOTSTRAP):
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    k = int(TAIL * draws)
    return means[k], means[draws - 1 - k]


def compare(graded32, graded7, names=("primary", "low_overlap", "decoy_interaction", "conflict_interaction")):
    """Descriptive checkpoint comparison on the families usable in both censuses: 32B minus 7B, paired by family."""
    common = sorted(set(graded32["result"]["usable_families"]) & set(graded7["result"]["usable_families"]))
    out = {"families": common}
    for name in names:
        a = graded32["result"]["contrasts"][name]["per_family"]
        b = graded7["result"]["contrasts"][name]["per_family"]
        diffs = [a[f] - b[f] for f in common]
        lower, upper = bootstrap(diffs) if diffs else (None, None)
        out[name] = {"mean_32b": sum(a[f] for f in common) / len(common) if common else None,
                     "mean_7b": sum(b[f] for f in common) / len(common) if common else None,
                     "mean_difference": sum(diffs) / len(diffs) if diffs else None,
                     "lower": lower, "upper": upper}
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
    v1, redesign, graded = (load(p) for p in argv[:3])
    out = {"table": "olmo32-screen-v1", "decision": decide(v1, redesign, graded)}
    if "--compare-7b" in argv:
        out["comparison_with_7b_descriptive"] = compare(graded, load(argv[argv.index("--compare-7b") + 1]))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
