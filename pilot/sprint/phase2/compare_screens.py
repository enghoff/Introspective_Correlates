"""Repeatability of the Phase 2 eligibility screen (addendum v2, docs/sprint-phase2-v2.md): compares two screen
ledgers of the same material, row by row, and the eligibility each gives. Written before the v2 session; descriptive
only (the v2 session's own decisions govern).

Reports:
- rows present in both ledgers, and rows present in only one;
- rows whose results are exactly equal;
- for unequal rows, the largest absolute difference in any number (margins, per-order margins, label masses, probe
  scores, prototype separations), and every reading that changes sense under rules.sense (row, path, both senses);
- the families whose eligibility, chosen variant or unresolved kind differs, with both values of each per variant,
  and any difference in the exploration and validation sets.
Usage: python -B pilot/sprint/phase2/compare_screens.py <screen.jsonl A> <screen.jsonl B> <material json> [--out FILE]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import rules  # noqa: E402


def rows(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r["kind"] == "session":
            continue
        c = r["config"]
        out[(r["kind"], c["group"], c["word"], c.get("variant"))] = r
    return out


def numbers(value, path=""):
    """Every number in a result, by path."""
    if isinstance(value, bool) or value is None:
        return
    if isinstance(value, (int, float)):
        yield path, float(value)
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from numbers(v, f"{path}/{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from numbers(v, f"{path}/{i}")


def answer_lists(value, path=""):
    """Every two-question answer list (a reading), by path."""
    if isinstance(value, list) and len(value) == 2 and all(isinstance(b, dict) and "margin" in b for b in value):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from answer_lists(v, f"{path}/{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from answer_lists(v, f"{path}/{i}")


def compare(a_path, b_path, material):
    a, b = rows(a_path), rows(b_path)
    common = sorted(set(a) & set(b), key=str)
    report = {"rows_a": len(a), "rows_b": len(b), "rows_common": len(common),
              "only_a": [list(k) for k in sorted(set(a) - set(b), key=str)],
              "only_b": [list(k) for k in sorted(set(b) - set(a), key=str)]}
    equal, max_diff, worst, readings, changed = 0, 0.0, None, 0, []
    for key in common:
        ra, rb = a[key]["result"], b[key]["result"]
        if ra == rb:
            equal += 1
        na, nb = dict(numbers(ra)), dict(numbers(rb))
        for p in set(na) & set(nb):
            d = abs(na[p] - nb[p])
            if d > max_diff:
                max_diff, worst = d, [list(key), p]
        la, lb = dict(answer_lists(ra)), dict(answer_lists(rb))
        for p in sorted(set(la) & set(lb)):
            readings += 1
            sa, sb = rules.sense(la[p]), rules.sense(lb[p])
            if sa != sb:
                changed.append({"row": list(key), "path": p, "sense": [sa, sb]})
    report.update({"rows_exactly_equal": equal, "max_abs_difference": max_diff, "max_at": worst,
                   "readings_compared": readings, "readings_changing_sense": len(changed), "changed_readings": changed})
    ea = rules.eligibility(list(a.values()), material["validation_order"], 64)
    eb = rules.eligibility(list(b.values()), material["validation_order"], 64)
    fam_diff = []
    for name in sorted(set(ea["families"]) | set(eb["families"])):
        fa, fb = ea["families"].get(name), eb["families"].get(name)
        if fa is None or fb is None:
            fam_diff.append({"family": name, "present": [fa is not None, fb is not None]})
            continue
        if fa["chosen"] != fb["chosen"] or any(
                fa["variants"][v]["eligible"] != fb["variants"][v]["eligible"]
                or fa["variants"][v].get("unresolved_kind") != fb["variants"][v].get("unresolved_kind")
                for v in rules.VARIANTS):
            fam_diff.append({"family": name, "chosen": [fa["chosen"], fb["chosen"]],
                             "eligible": {v: [fa["variants"][v]["eligible"], fb["variants"][v]["eligible"]] for v in rules.VARIANTS},
                             "unresolved_kind": {v: [fa["variants"][v].get("unresolved_kind"), fb["variants"][v].get("unresolved_kind")]
                                                 for v in rules.VARIANTS}})
    report.update({"families_differing": fam_diff,
                   "exploration": [ea["exploration"], eb["exploration"]],
                   "validation": [ea["validation"], eb["validation"]],
                   "decisions_equal": ea["exploration"] == eb["exploration"] and ea["validation"] == eb["validation"]})
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("a", type=Path)
    parser.add_argument("b", type=Path)
    parser.add_argument("material", type=Path)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    report = compare(args.a, args.b, json.loads(args.material.read_text(encoding="utf-8")))
    text = json.dumps(report, indent=1)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
