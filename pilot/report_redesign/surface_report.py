"""Label-using surface search on the redesign material (reported, not a run-time gate).

Same/changed: v1's pilot/screen/surface_search.py run unchanged on this material (two-feature rules,
leave-one-frame-out 1-NN, decision trees in-sample and leave-one-frame-out).
Cannot-tell: single first-answer feature thresholds separating the 24 cannot-tell histories from the 48
determinate ones, and the 12 uncommitted from the 48 determinate. These cues exist by construction (a
cannot-tell first answer states no reading); the search shows how far plain text features go.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/report_redesign/surface_report.py
"""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "screen")]

import plan as v1plan
import surface_search
from plan_redesign import MATERIAL, load


def first_answer_features(text, second):
    content = lambda t: {w for w in v1plan.words(t) if w not in v1plan.STOPWORDS}
    return {"words": float(len(v1plan.words(text))), "chars": float(len(text)),
            "shared_content_with_second": float(len(content(text) & content(second))),
            "first_word_equal": float(v1plan.words(text)[:1] == v1plan.words(second)[:1]),
            "starts_like_second": float(text.split(",")[0] == second.split(",")[0])}


def cannot_tell_search(material):
    rows = []
    for f in material["gate2"]["frames"]:
        for final in (0, 1):
            second = f["senses"][final]["second_answer"]
            for condition in ("changed", "same"):
                rows.append(("determinate", first_answer_features(f["first_answers"][f"{condition}:f{final}"]["text"], second)))
            kind = f["cannot_tell_kinds"][f"f{final}"]
            text = f["unrelated"]["answer"] if kind == "unrelated" else f["uncommitted"]
            rows.append((kind, first_answer_features(text, second)))
    out = {}
    for positive in (("unrelated", "uncommitted"), ("uncommitted",)):
        use = [r for r in rows if r[0] == "determinate" or r[0] in positive]
        best = (0.0, None)
        for name in use[0][1]:
            for t in sorted({r[1][name] for r in use}):
                for high in (True, False):
                    tp = sum((r[1][name] >= t) == high for r in use if r[0] != "determinate")
                    tn = sum((r[1][name] >= t) != high for r in use if r[0] == "determinate")
                    n_pos = sum(r[0] != "determinate" for r in use)
                    balanced = (tp / n_pos + tn / 48) / 2
                    if balanced > best[0]:
                        best = (balanced, f"{'+'.join(positive)} iff {name} {'>=' if high else '<'} {t:g}: {tp}/{n_pos} and {tn}/48")
        out["+".join(positive)] = {"best_balanced_accuracy": round(best[0], 4), "rule": best[1]}
    return out


def main():
    material = load()
    surface_search.MATERIAL = MATERIAL
    print("same/changed (v1 surface_search, unchanged):", flush=True)
    surface_search.main()
    print(json.dumps({"cannot_tell_single_feature": cannot_tell_search(material)}, indent=1))


if __name__ == "__main__":
    main()
