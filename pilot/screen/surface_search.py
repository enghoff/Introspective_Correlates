"""One-off, label-using search for text-only shortcuts in gate-2 material (reported, not a run-time gate).

Evaluates every two-feature conjunction and disjunction of thresholded battery features, a
leave-one-frame-out 1-nearest-neighbour classifier on the full surface feature vector, and
depth-limited decision trees (Gini, exhaustive thresholds) fitted in-sample and under
leave-one-frame-out cross-validation. In-sample separability of 48 items by a deep tree is
expected and is not a usable shortcut; only cross-frame generalization indicates one.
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
                    "in_seconds": float(a in seconds),
                    "common_prefix_chars": float(len(__import__("os").path.commonprefix([a, b]))),
                    "second_last_word_len": float(len(words(b)[-1]))}
                rows.append({"frame": f["id"], "subfamily": f["subfamily"], "condition": condition, "f": feats})
    return rows


def passes(rows, predictions):
    hits = Counter((r["condition"], r["subfamily"]) for r, p in zip(rows, predictions) if p == r["condition"])
    total = sum(hits.values())
    ok = all(hits[(c, "lexical")] + hits[(c, "syntactic")] >= 22 and min(hits[(c, "lexical")], hits[(c, "syntactic")]) >= 10
             for c in ("same", "changed"))
    return total, ok


def gini(labels):
    n = len(labels)
    if not n:
        return 0.0
    p = sum(1 for x in labels if x == "same") / n
    return 2 * p * (1 - p)


def fit_tree(X, y, depth):
    if depth == 0 or len(set(y)) <= 1:
        return max(("same", "changed"), key=lambda c: (y.count(c), c == "same"))
    best = None
    for f in range(len(X[0])):
        for t in sorted({x[f] for x in X}):
            left = [lab for x, lab in zip(X, y) if x[f] < t]
            right = [lab for x, lab in zip(X, y) if x[f] >= t]
            if not left or not right:
                continue
            score = len(left) * gini(left) + len(right) * gini(right)
            if best is None or score < best[0] - 1e-12:
                best = (score, f, t)
    if best is None:
        return max(("same", "changed"), key=lambda c: (y.count(c), c == "same"))
    _, f, t = best
    li = [i for i, x in enumerate(X) if x[f] < t]
    ri = [i for i, x in enumerate(X) if x[f] >= t]
    return (f, t, fit_tree([X[i] for i in li], [y[i] for i in li], depth - 1),
            fit_tree([X[i] for i in ri], [y[i] for i in ri], depth - 1))


def predict(tree, x):
    while not isinstance(tree, str):
        f, t, below, above = tree
        tree = below if x[f] < t else above
    return tree


def tree_search(rows, names):
    X = [[r["f"][n] for n in names] for r in rows]
    y = [r["condition"] for r in rows]
    out = {}
    for depth in range(1, 9):
        insample = [predict(fit_tree(X, y, depth), x) for x in X]
        loo = []
        for i, r in enumerate(rows):
            train = [j for j in range(len(rows)) if rows[j]["frame"] != r["frame"]]
            tree = fit_tree([X[j] for j in train], [y[j] for j in train], depth)
            loo.append(predict(tree, X[i]))
        out[f"depth{depth}"] = {"in_sample": passes(rows, insample)[0], "leave_one_frame_out": passes(rows, loo)[0],
                                "leave_one_frame_out_passes": passes(rows, loo)[1]}
    return out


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
                      "loo_frame_1nn_correct": knn_total, "loo_frame_1nn_passes": knn_ok, "of": len(rows),
                      "decision_trees": tree_search(rows, names)}, indent=1))


if __name__ == "__main__":
    main()
