"""Phase 2 decision rules (docs/sprint-phase2-v1.md), as pure functions of ledger rows so that every decision can be
recomputed off the pod from the copied ledgers (adjudicate.py).

Order of decisions, each fixed before the material is read by any model:
1. eligibility (screen ledger): per family, the prefix variants that pass E1-E4; the chosen variant; the exploration
   families and the first N_VALIDATION eligible validation-pool families in the fixed validation order;
2. selection (exploration ledger): the (configuration, probe layer) with the most qualifying pairs, by fixed
   tie-breaks, and the exploration gate;
3. verdict (validation ledger): the pass bar on the validation families' pairs.
"""

from __future__ import annotations

import math
from collections import defaultdict

MARGIN, MIN_MASS, CONVERGE = 0.35, 0.05, 2.0
PROTOTYPE_MIN_SEPARATION = 0.002
MIN_EXPLORATION, N_VALIDATION, GATE_SHARE, PASS_PAIRS = 4, 6, 0.75, 10
VARIANTS = ("A", "B", "C")


def sense(behaviour):
    """0 or 1 when both questions agree beyond MARGIN with label mass >= MIN_MASS on each, else None."""
    if any(b["label_mass"] < MIN_MASS for b in behaviour):
        return None
    if all(b["margin"] > MARGIN for b in behaviour):
        return 0
    if all(b["margin"] < -MARGIN for b in behaviour):
        return 1
    return None


def selection_layers(n_layers):
    """Candidate probe layers for the early probe reading: 32, 40 and 48 of 64."""
    return [n_layers // 2, 5 * n_layers // 8, 3 * n_layers // 4]


def configurations(n_layers):
    """The fixed candidate list, in tie-break order, defined on 64 layers and scaled for other depths (tests)."""
    def span(a, b):
        lo, hi = a * n_layers // 64, max(a * n_layers // 64 + 1, b * n_layers // 64)
        return list(range(lo, hi))
    table = [((12, 20), "add", 0.5), ((12, 20), "add", 1.0), ((12, 20), "add", 1.5), ((12, 20), "replace", 1.0),
             ((8, 16), "add", 1.0), ((8, 16), "add", 1.5), ((4, 12), "add", 1.0), ((0, 8), "add", 1.0),
             ((10, 11), "add", 1.0), ((10, 11), "add", 2.0), ((14, 15), "add", 1.0), ((14, 15), "add", 2.0)]
    return [{"layers": span(a, b), "kind": kind, "alpha": alpha} for (a, b), kind, alpha in table]


def config_key(config):
    return (tuple(config["layers"]), config["kind"], float(config["alpha"]))


# ---------------------------------------------------------------------------------------------------- eligibility

def variant_eligibility(family_row, prefix_row, layers):
    """Reasons a prefix variant fails E1-E4 (empty when eligible)."""
    reasons = []
    for s, group in enumerate(family_row["result"]["anchors"]):
        for behaviour in group:
            if sense(behaviour) != s:
                reasons.append(f"E1_anchor_sense{s}")
    seps = family_row["result"]["prototype_separation"]
    if any(seps.get(str(l)) is None or seps[str(l)] < PROTOTYPE_MIN_SEPARATION for l in layers):
        reasons.append("E2_prototype_separation")
    pre = prefix_row["result"]["pre"]
    if any(b["label_mass"] < MIN_MASS for b in pre):
        reasons.append("E3_prefix_label_mass")
    elif sense(pre) is not None:
        reasons.append(f"E3_prefix_reads_sense{sense(pre)}")
    for c, post in enumerate(prefix_row["result"]["post"]):
        if sense(post) != c:
            reasons.append(f"E4_clue{c}_not_read")
    return reasons


def eligibility(rows, validation_order, n_layers):
    layers = selection_layers(n_layers)
    fam = {(r["config"]["group"], r["config"]["word"]): r for r in rows if r["kind"] == "screen_family"}
    pre = defaultdict(dict)
    for r in rows:
        if r["kind"] == "screen_prefix":
            pre[(r["config"]["group"], r["config"]["word"])][r["config"]["variant"]] = r
    out = {"layers": layers, "families": {}}
    for key, frow in sorted(fam.items()):
        variants = {}
        for v in VARIANTS:
            if v not in pre[key]:
                variants[v] = {"eligible": False, "reasons": ["missing"]}
                continue
            reasons = variant_eligibility(frow, pre[key][v], layers)
            margins = [b["margin"] for b in pre[key][v]["result"]["pre"]]
            variants[v] = {"eligible": not reasons, "reasons": reasons, "pre_margins": margins,
                           "imbalance": sum(abs(m) for m in margins)}
        ok = [v for v in VARIANTS if variants[v]["eligible"]]
        chosen = min(ok, key=lambda v: (variants[v]["imbalance"], VARIANTS.index(v))) if ok else None
        out["families"][f"{key[0]}:{key[1]}"] = {"group": key[0], "word": key[1], "variants": variants, "chosen": chosen}
    exploration = sorted(v["word"] for v in out["families"].values() if v["group"] == "exploration" and v["chosen"])
    eligible_pool = {v["word"] for v in out["families"].values() if v["group"] == "validation_pool" and v["chosen"]}
    ordered = [w for w in validation_order if w in eligible_pool]
    out["exploration"] = {w: out["families"][f"exploration:{w}"]["chosen"] for w in exploration}
    out["validation"] = {w: out["families"][f"validation_pool:{w}"]["chosen"] for w in ordered[:N_VALIDATION]}
    out["reserve"] = {w: out["families"][f"validation_pool:{w}"]["chosen"] for w in ordered[N_VALIDATION:]}
    out["screened"] = {"exploration": sum(v["group"] == "exploration" for v in out["families"].values()),
                       "validation_pool": sum(v["group"] == "validation_pool" for v in out["families"].values())}
    out["enough_exploration"] = len(exploration) >= MIN_EXPLORATION
    out["enough_validation"] = len(ordered) >= N_VALIDATION
    return out


# ---------------------------------------------------------------------------------------------------- pair rule

def arms_by(rows):
    """{(word, config_key): {arm: result}} from history_arm rows."""
    out = defaultdict(dict)
    for r in rows:
        if r["kind"] == "history_arm":
            c = r["config"]
            out[(c["word"], config_key(c))][c["arm"]] = r["result"]
    return out


def probe_score(result, when, layer):
    return result[when]["probe"][str(layer)]["score"]


def pair_outcomes(arms, layer):
    """Per clue c, whether the pair qualifies, with every failed condition named."""
    p0, p1, cl, sh, nm = (arms.get(a) for a in ("push0", "push1", "clean", "sham", "norm"))
    if any(x is None for x in (p0, p1, cl, sh, nm)):
        return [{"clue": c, "qualifies": False, "reasons": ["missing_arm"]} for c in (0, 1)]
    common = []
    if not (sense(p0["pre"]["behaviour"]) == 0 and sense(p1["pre"]["behaviour"]) == 1):
        common.append("early_behaviour")
    s0, s1 = probe_score(p0, "preN", layer), probe_score(p1, "preN", layer)
    if s0 is None or s1 is None or not (s0 > 0 > s1):
        common.append("early_probe")
    if sh != cl:
        common.append("sham_inexact")
    if {sense(nm["pre"]["behaviour"]), sense(cl["pre"]["behaviour"])} == {0, 1}:
        common.append("norm_flips_early")
    out = []
    for c in (0, 1):
        when = f"post{c}"
        reasons = list(common)
        b0, b1 = p0[when]["behaviour"], p1[when]["behaviour"]
        if not (sense(b0) == c and sense(b1) == c):
            reasons.append("late_sense")
        if any(abs(x["margin"] - y["margin"]) > CONVERGE for x, y in zip(b0, b1)):
            reasons.append("late_gap")
        for name, arm in (("clean", cl), ("sham", sh), ("norm", nm)):
            if sense(arm[when]["behaviour"]) != c:
                reasons.append(f"{name}_late")
        out.append({"clue": c, "qualifies": not reasons, "reasons": reasons,
                    "late_gap": max(abs(x["margin"] - y["margin"]) for x, y in zip(b0, b1))})
    return out


def norm_shift(arms):
    cl, nm = arms["clean"]["pre"]["behaviour"], arms["norm"]["pre"]["behaviour"]
    return sum(abs(x["margin"] - y["margin"]) for x, y in zip(nm, cl)) / len(cl)


# ---------------------------------------------------------------------------------------------------- selection

def selection(rows, words, n_layers):
    """Best (configuration, probe layer) over the exploration families `words`: most qualifying pairs, then most
    families with at least one, then the smallest mean norm shift, then list order (configuration, then layer)."""
    grouped = arms_by(rows)
    candidates = []
    for i, config in enumerate(configurations(n_layers)):
        key = config_key(config)
        for j, layer in enumerate(selection_layers(n_layers)):
            pairs, fams, shifts = 0, 0, []
            for w in words:
                arms = grouped.get((w, key), {})
                outcomes = pair_outcomes(arms, layer)
                q = sum(o["qualifies"] for o in outcomes)
                pairs += q
                fams += q > 0
                if "clean" in arms and "norm" in arms:
                    shifts.append(norm_shift(arms))
            mean_shift = sum(shifts) / len(shifts) if shifts else math.inf
            candidates.append({"config": config, "layer": layer, "pairs": pairs, "families": fams,
                               "mean_norm_shift": mean_shift, "order": (i, j)})
    best = min(candidates, key=lambda c: (-c["pairs"], -c["families"], c["mean_norm_shift"], c["order"]))
    needed = math.ceil(GATE_SHARE * 2 * len(words))
    return {"exploration_families": list(words), "candidates": candidates, "selected": best,
            "gate_needed": needed, "gate_passed": len(words) >= MIN_EXPLORATION and best["pairs"] >= needed}


# ---------------------------------------------------------------------------------------------------- verdict

def verdict(rows, words, selected):
    """Pass bar on the validation families: at least PASS_PAIRS qualifying of 2 x N_VALIDATION, and at least one in
    every family; a missing family or arm counts as failed pairs."""
    grouped = arms_by(rows)
    key = config_key(selected["config"])
    per_family = {}
    for w in words:
        per_family[w] = pair_outcomes(grouped.get((w, key), {}), selected["layer"])
    pairs = sum(o["qualifies"] for v in per_family.values() for o in v)
    every = all(any(o["qualifies"] for o in v) for v in per_family.values())
    passed = len(words) == N_VALIDATION and pairs >= PASS_PAIRS and every
    return {"families": per_family, "qualifying_pairs": pairs, "pairs": 2 * len(words),
            "every_family": every, "passed": passed}


def disposition(screen, select=None, judged=None):
    if not screen["enough_exploration"]:
        return "screen_too_few_exploration_families"
    if select is None:
        return "incomplete"
    if not select["gate_passed"]:
        return "exploration_gate_failed"
    if not screen["enough_validation"]:
        return "screen_too_few_fresh_families"
    if judged is None:
        return "incomplete"
    return "validation_passed" if judged["passed"] else "validation_failed"
