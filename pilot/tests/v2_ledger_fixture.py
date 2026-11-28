"""Exercise v2 qualification decisions with a known ledger, without model weights."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "redesign"))

from ledger import PHASES, load_families, planned_items, semantic_sense, summarize, validate_ledger


def rejected(rows, families):
    try:
        validate_ledger(rows, families)
    except ValueError:
        return True
    return False


def controls():
    assert semantic_sense([0.1, 1], [0.36, 0.9]) == 0
    assert semantic_sense([-0.1, -1], [-0.36, -0.9]) == 1
    assert semantic_sense([-0.1, 1], [0.36, 0.9]) is None
    assert semantic_sense([1, 1], [0.35, 0.9]) is None

    families = load_families()
    rows = []
    for family in families:
        for phase in PHASES:
            for item in planned_items(family, phase):
                sense = item["expected"]
                rows.append({
                    **item, "behavior": sense, "probe": {"sense": sense},
                    "ab": {"sense": sense}, "joint": sense, "replay": {"passed": True},
                })
    assert summarize(rows, families)["passed"]
    assert rejected(rows[1:], families)
    assert rejected([rows[0], *rows], families)
    assert rejected([*rows[:2], {**rows[2], "expected": 1}, *rows[3:]], families)

    null_failed = [{**r, "replay": {"passed": False}} if i == 0 else r for i, r in enumerate(rows)]
    assert not summarize(null_failed, families)["passed"]
    concentrated_misses = [{**r, "joint": None} if i in (2, 3) else r for i, r in enumerate(rows)]
    outcome = summarize(concentrated_misses, families)
    assert outcome["phases"]["early"]["joint_correct"] == 10
    assert not outcome["passed"]  # the same-family and same-sense minima both fail


if __name__ == "__main__":
    controls()
    print("V2 ledger fixture passed both phases and rejected corruptions, null drift and concentrated misses.")
