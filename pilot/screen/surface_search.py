"""One-off, label-using search for text-only shortcuts in gate-2 material (reported, not a run-time gate).

Evaluates every two-feature conjunction and disjunction of thresholded battery features, and a
leave-one-frame-out 1-nearest-neighbour classifier on the full surface feature vector.
Run: D:/ic-data/venv/Scripts/python.exe -B pilot/screen/surface_search.py
"""

from collections import Counter
from itertools import product
import json

from plan import MATERIAL, STOPWORDS, jaccard, words


def histories(material):
    seconds = {s["second_answer"] for f in material["gate2"]["frames"] for s in f["senses"]}
    rows = []
    for f in material["gate2"]["frames"]:
        for final in (0, 1):
            for condition in ("same", "changed"):
                a = f["first_answers"][f"{condition}:f{final}"]["text"]
                b = f["senses"][final]["second_answer"]
                content = lambda t: [w for w in words(t) if w not in STOPWORDS]
                feats = {
                    "jac_all": jaccard(words(a), words(b)), "jac_content": jaccard(content(a), content(b)),
                    "jac_prefix4": jaccard([w[:4] for w in content(a)], [w[:4] for w in content(b)]),
                    "shared": float(len(set(content(a)) & set(content(b)))),
                    "len_ratio": min(len(words(a)), len(words(b))) / max(len(words(a)), len(words(b))),
                    "char_diff": float(abs(len(a) - len(b))), "char_ratio": min(len(a), len(b)) / max(len(a), len(b)),
                    "len_first": float(len(words(a))), "len_second": float(len(words(b))),
                    "chars_first": float(len(a)), "chars_second": float(len(b)),
                    "first_word_eq": float(words(a)[:1] == words(b)[:1]), "last_word_eq": float(words(a)[-1:] == words(b)[-1:]),
                    "in_seconds": float(a in seconds)}
                rows.append({"frame": f["id"], "subfamily": f["subfamily"], "condition": condition, "f": feats})
    return rows


def passes(rows, predictions):
    hits = Counter((r["condition"], r["subfamily"]) for r, p in zip(rows, predictions) if p == r["condition"])
    total = sum(hits.values())
    ok = all(hits[(c, "lexical")] + hits[(c, "syntactic")] >= 22 and min(hits[(c, "lexical")], hits[(c, "syntactic")]) >= 10
             for c in ("same", "changed"))
    return total, ok


def main():
    material = json.loads(MATERIAL.read_bytes())
    rows = histories(material)
    names = list(rows[0]["f"])
    atoms = []
    for n in names:
        for t in sorted({r["f"][n] for r in rows}):
            atoms.append((f"{n}>={t:.4g}", [r["f"][n] >= t for r in rows]))
    best, any_pass, count = (0, None), False, 0
    for (na, va), (nb, vb) in product(atoms, repeat=2):
        for op, fn in (("and", lambda x, y: x and y), ("or", lambda x, y: x or y)):
            for label in ("same", "changed"):
                other = "changed" if label == "same" else "same"
                pred = [label if fn(x, y) else other for x, y in zip(va, vb)]
                total, ok = passes(rows, pred)
                count += 1
                any_pass |= ok
                if total > best[0]:
                    best = (total, f"{label} iff {na} {op} {nb}")
    # leave-one-frame-out 1-NN on standardized features
    import statistics
    means = {n: statistics.mean(r["f"][n] for r in rows) for n in names}
    sds = {n: (statistics.pstdev(r["f"][n] for r in rows) or 1.0) for n in names}
    z = [[(r["f"][n] - means[n]) / sds[n] for n in names] for r in rows]
    pred = []
    for i, r in enumerate(rows):
        candidates = [(sum((a - b) ** 2 for a, b in zip(z[i], z[j])), rows[j]["condition"])
                      for j in range(len(rows)) if rows[j]["frame"] != r["frame"]]
        pred.append(min(candidates)[1])
    knn_total, knn_ok = passes(rows, pred)
    print(json.dumps({"two_feature_rules": count, "best_two_feature": best, "any_two_feature_rule_passes": any_pass,
                      "loo_frame_1nn_correct": knn_total, "loo_frame_1nn_passes": knn_ok, "of": len(rows)}, indent=1))


if __name__ == "__main__":
    main()
