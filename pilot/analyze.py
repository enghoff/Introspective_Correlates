"""Summarize preserved pilot observations without loading PyTorch."""

import argparse
from collections import Counter
import json
from pathlib import Path


def calibration_gate(rows):
    correct = [row for row in rows if row["measured"]["sense"] == row["expected"]]
    families = Counter(row["family"] for row in correct)
    senses = Counter(row["expected"] for row in correct)
    return {
        "correct": len(correct),
        "total": len(rows),
        "per_family": dict(families),
        "per_sense": dict(senses),
        "passed": (len(rows) == 12 and len(correct) >= 10 and
                   len(families) == 3 and min(families.values()) >= 3 and
                   senses[0] >= 5 and senses[1] >= 5),
    }


def opposite(first, second):
    return first is not None and second is not None and first != second


def assess_pair(arms, correct):
    early = {name: arm["early"]["sense"] for name, arm in arms.items()}
    late = {name: arm["late"]["sense"] for name, arm in arms.items()}
    q0 = arms["donor_0"]["late"]["behavior"]["question_margins_nats"]
    q1 = arms["donor_1"]["late"]["behavior"]["question_margins_nats"]
    gaps = [abs(a - b) for a, b in zip(q0, q1, strict=True)]
    checks = {
        "early_opposite_as_assigned": (early["donor_0"], early["donor_1"]) == (0, 1),
        "late_both_correct": late["donor_0"] == late["donor_1"] == correct,
        "final_margins_within_2_nats": max(gaps) <= 2,
        "clean_and_sham_correct": late["clean"] == late["sham"] == correct,
        "norm_behavior_correct": arms["norm"]["late"]["behavior"]["sense"] == correct,
        "norm_does_not_reverse_clean": not opposite(early["norm"], early["clean"]),
        "same_sense_donors_do_not_split": not any(
            opposite(early[f"context_{s}_0"], early[f"context_{s}_1"]) for s in (0, 1)
        ),
    }
    return {
        "qualifies": all(checks.values()), "checks": checks,
        "early": early, "late": late, "final_margin_gaps_nats": gaps,
    }


def summarize_histories(rows):
    pairs = {(row["family"], row["correct"]): assess_pair(row["arms"], row["correct"])
             for row in rows}
    if len(rows) != 8 or len(pairs) != 8:
        raise ValueError("Expected eight distinct planned pairs")
    passed = [key for key, pair in pairs.items() if pair["qualifies"]]
    return {
        "qualifying": len(passed), "planned": 8,
        "qualifying_families": sorted({key[0] for key in passed}),
        "qualifying_final_senses": sorted({key[1] for key in passed}),
        "pairs": [{"family": key[0], "correct": key[1], **value}
                  for key, value in pairs.items()],
    }


def analyze(path):
    with path.open(encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle]
    if rows and all(row["type"] == "history" for row in rows):
        return summarize_histories(rows)
    calibration = calibration_gate([row for row in rows if row["type"] == "known_sense"])
    controls = [row for row in rows if row["type"] == "control_checks"]
    checks = controls[0]["checks"] if len(controls) == 1 else {}
    return {
        "calibration": calibration, "controls": checks,
        "passed": calibration["passed"] and bool(checks) and all(checks.values()),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.events), indent=2))
