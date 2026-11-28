"""Frozen v2 item ledger and finite-set decision rules."""

from collections import Counter
import json
from pathlib import Path

DATA = Path(__file__).with_name("calibration-v2.json")
PHASES = ("early", "late")
MIN_SHIFT_NATS = 0.35
REPLAY_TOLERANCE = 0.002


def load_families():
    families = json.loads(DATA.read_text(encoding="utf-8"))["families"]
    if len(families) != 3 or len({f["word"] for f in families}) != 3:
        raise ValueError("Expected three distinct calibration families")
    v1 = json.loads((DATA.parents[1] / "stimuli-v1.json").read_text(encoding="utf-8"))
    used = {item["word"] for split in v1.values() for item in split}
    if used.intersection(f["word"] for f in families):
        raise ValueError("A calibration family overlaps v1")
    for family in families:
        if len(family["questions"]) != 2 or len(set(family["senses"])) != 2:
            raise ValueError("Expected two question phrasings and two distinct senses")
        for key in ("early", "late", "earlyAnchors", "lateAnchors"):
            groups = family[key]
            if len(groups) != 2 or any(len(group) != 2 for group in groups):
                raise ValueError(f"Expected two examples per sense in {key}")
        text_sets = [set(sum(family[key], [])) for key in
                     ("early", "late", "earlyAnchors", "lateAnchors")]
        if len(set.union(*text_sets)) != 16:
            raise ValueError("Anchor or test passages are duplicated")
    return families


def planned_items(family, phase):
    common = {"family": family["word"], "phase": phase}
    yield {**common, "kind": "null", "passage": family["neutral"], "expected": None}
    yield {**common, "kind": "ambiguous", "passage": family["ambiguous"], "expected": None}
    for sense, passages in enumerate(family[phase]):
        for passage in passages:
            if phase == "late":
                passage = family["ambiguous"] + " " + passage
            yield {**common, "kind": "positive", "passage": passage, "expected": sense}


def validate_ledger(rows, families, complete=True):
    planned = [item for family in families for phase in PHASES
               for item in planned_items(family, phase)]
    observed = [{key: row[key] for key in item} for row, item in zip(rows, planned)]
    count_ok = len(rows) == len(planned) if complete else len(rows) <= len(planned)
    if not count_ok or observed != planned[:len(rows)]:
        raise ValueError("Calibration ledger differs from the frozen item order or truth")


def semantic_sense(raw, adjusted):
    for sense, sign in enumerate((1, -1)):
        if all(sign * value > 0 for value in raw) and all(
            sign * value > MIN_SHIFT_NATS for value in adjusted
        ):
            return sense
    return None


def summarize(rows, families):
    validate_ledger(rows, families)
    result = {"phases": {}}
    for phase in PHASES:
        positives = [r for r in rows if r["phase"] == phase and r["kind"] == "positive"]
        correct = [r for r in positives if r["joint"] == r["expected"]]
        by_family = Counter(r["family"] for r in correct)
        by_sense = Counter(r["expected"] for r in correct)
        result["phases"][phase] = {
            "behavior_correct": sum(r["behavior"] == r["expected"] for r in positives),
            "representation_correct": sum(r["probe"]["sense"] == r["expected"] for r in positives),
            "ab_correct": sum(r["ab"]["sense"] == r["expected"] for r in positives),
            "joint_correct": len(correct), "total": len(positives),
            "family_correct": {f["word"]: by_family[f["word"]] for f in families},
            "sense_correct": [by_sense[sense] for sense in (0, 1)],
            "passed": (len(correct) >= 10 and all(by_family[f["word"]] >= 3 for f in families)
                       and all(by_sense[sense] >= 5 for sense in (0, 1))),
        }
    null_rows = [r for r in rows if r["kind"] == "null"]
    result["null"] = {"passed": sum(row["replay"]["passed"] for row in null_rows), "total": 6}
    result["passed"] = result["null"]["passed"] == 6 and all(
        phase["passed"] for phase in result["phases"].values()
    )
    return result
