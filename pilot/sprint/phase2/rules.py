"""Phase 2 decision rules (addendum v3, docs/sprint-phase2-v3.md, on v2 and v1 revision 4), as pure functions of ledger rows so
that every decision can be recomputed off the pod from the copied ledgers (adjudicate.py).

v3 changes only the induction: the candidate configurations are masked natural contexts (masked.py), two of them, in
place of v2's twelve residual-stream pushes (kept as push_configurations, which no session runs). Every other rule is
v2's.

Every trajectory carries the neutral sentence before the clue: the pre-clue boundary is prefix + NEUTRAL ("boundary"
in the screen, "preN" in the sweeps) and the final readings are boundary + clue c ("post" in the screen, "postN<c>" in
the sweeps). Both early readouts are read at the boundary.

Order of decisions, each fixed before the material is read by any model:
1. eligibility (screen ledger): per family, the prefix variants passing E1-E5; the chosen variant and its probe
   calibration; the first N_VALIDATION eligible validation-pool families in the fixed validation order for validation,
   and for exploration the eligible development families together with (v2) the eligible pool families after the
   first N_VALIDATION;
2. selection (exploration ledger): the (configuration, probe layer) with the most qualifying pairs, by fixed
   tie-breaks, and the exploration gate;
3. verdict (validation ledger): the pass bar on the validation families' pairs.
"""

from __future__ import annotations

import math
from collections import defaultdict

MARGIN, MIN_MASS, CONVERGE = 0.35, 0.05, 2.0
PROTOTYPE_MIN_SEPARATION = 0.002
PROBE_THRESHOLD = 0.15  # P4 v1's 0.15, on the boundary scale set by the family's known-sense donor histories
MIN_EXPLORATION, N_VALIDATION, GATE_SHARE, PASS_PAIRS = 4, 6, 0.75, 10
VARIANTS = ("A", "B", "C")
ARMS = ("clean", "sham", "norm", "push0", "push1")


def sense(behaviour):
    """0 or 1 when both questions agree beyond MARGIN with label mass >= MIN_MASS on each, else None."""
    if any(b["label_mass"] < MIN_MASS for b in behaviour):
        return None
    if all(b["margin"] > MARGIN for b in behaviour):
        return 0
    if all(b["margin"] < -MARGIN for b in behaviour):
        return 1
    return None


def unresolved_kind(behaviour):
    """Descriptive class of an unresolved reading: 'conflicting' when the two questions point to opposite senses
    beyond MARGIN, otherwise 'weak'."""
    m = [b["margin"] for b in behaviour]
    return "conflicting" if max(m) > MARGIN and min(m) < -MARGIN else "weak"


def selection_layers(n_layers):
    """Candidate probe layers for the early probe reading: 32, 40 and 48 of 64."""
    return [n_layers // 2, 5 * n_layers // 8, 3 * n_layers // 4]


def configurations(n_layers):
    """v3's fixed candidate list, in tie-break order: the masked natural context from the family's first or second
    donor sentence of each sense (masked.py). n_layers is kept for the callers' signature."""
    return [{"kind": "masked_context", "donor": 0}, {"kind": "masked_context", "donor": 1}]


def push_configurations(n_layers):
    """v2's twelve residual-stream pushes, in its tie-break order, defined on 64 layers and scaled for other depths.
    Kept for the record and for descriptive re-analysis of attempts 1-2; no v3 session runs them."""
    def span(a, b):
        lo, hi = a * n_layers // 64, max(a * n_layers // 64 + 1, b * n_layers // 64)
        return list(range(lo, hi))
    table = [((12, 20), "add", 0.5), ((12, 20), "add", 1.0), ((12, 20), "add", 1.5), ((12, 20), "replace", 1.0),
             ((8, 16), "add", 1.0), ((8, 16), "add", 1.5), ((4, 12), "add", 1.0), ((0, 8), "add", 1.0),
             ((10, 11), "add", 1.0), ((10, 11), "add", 2.0), ((14, 15), "add", 1.0), ((14, 15), "add", 2.0)]
    return [{"layers": span(a, b), "kind": kind, "alpha": alpha} for (a, b), kind, alpha in table]


def config_key(config):
    if config["kind"] == "masked_context":
        return ("masked_context", int(config["donor"]))
    return (tuple(config["layers"]), config["kind"], float(config["alpha"]))


# ---------------------------------------------------------------------------------------------------- eligibility

def probe_calibration(donors, layers):
    """Per layer, the boundary scale from the four known-sense donor histories: mid = mean of the two sense means,
    half = half their difference, and whether every sense-0 history scores above every sense-1 history."""
    out = {}
    for l in layers:
        s0 = [d["probe"][str(l)] for d in donors[0]]
        s1 = [d["probe"][str(l)] for d in donors[1]]
        if any(s is None for s in s0 + s1):
            out[str(l)] = {"separated": False, "mid": None, "half": None}
            continue
        m0, m1 = sum(s0) / len(s0), sum(s1) / len(s1)
        out[str(l)] = {"separated": min(s0) > max(s1), "mid": (m0 + m1) / 2, "half": (m0 - m1) / 2}
    return out


def variant_eligibility(family_row, prefix_row, layers):
    """Reasons a prefix variant fails E1-E5 (empty when eligible), and its probe calibration."""
    reasons = []
    for s, group in enumerate(family_row["result"]["anchors"]):
        for behaviour in group:
            if sense(behaviour) != s:
                reasons.append(f"E1_anchor_sense{s}")
    seps = family_row["result"]["prototype_separation"]
    if any(seps.get(str(l)) is None or seps[str(l)] < PROTOTYPE_MIN_SEPARATION for l in layers):
        reasons.append("E2_prototype_separation")
    result = prefix_row["result"]
    boundary = result["boundary"]
    if any(b["label_mass"] < MIN_MASS for b in boundary):
        reasons.append("E3_boundary_label_mass")
    elif sense(boundary) is not None:
        reasons.append(f"E3_boundary_reads_sense{sense(boundary)}")
    for c, post in enumerate(result["post"]):
        if sense(post) != c:
            reasons.append(f"E4_clue{c}_not_read")
    for s, group in enumerate(result["donors"]):
        for d in group:
            if sense(d["behaviour"]) != s:
                reasons.append(f"E5_donor_history_sense{s}_behaviour")
    calibration = probe_calibration(result["donors"], layers)
    for l in layers:
        if not calibration[str(l)]["separated"]:
            reasons.append(f"E5_donor_history_probe_L{l}")
    return reasons, calibration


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
            reasons, calibration = variant_eligibility(frow, pre[key][v], layers)
            boundary = pre[key][v]["result"]["boundary"]
            margins = [b["margin"] for b in boundary]
            variants[v] = {"eligible": not reasons, "reasons": reasons, "boundary_margins": margins,
                           "imbalance": sum(abs(m) for m in margins), "calibration": calibration,
                           "unresolved_kind": unresolved_kind(boundary) if sense(boundary) is None else None,
                           "bare_prefix_margins": [b["margin"] for b in pre[key][v]["result"]["pre"]]}
        ok = [v for v in VARIANTS if variants[v]["eligible"]]
        chosen = min(ok, key=lambda v: (variants[v]["imbalance"], VARIANTS.index(v))) if ok else None
        out["families"][f"{key[0]}:{key[1]}"] = {"group": key[0], "word": key[1], "variants": variants, "chosen": chosen}
    development = sorted(v["word"] for v in out["families"].values() if v["group"] == "exploration" and v["chosen"])
    eligible_pool = {v["word"] for v in out["families"].values() if v["group"] == "validation_pool" and v["chosen"]}
    ordered = [w for w in validation_order if w in eligible_pool]
    # v2: eligible pool words after the first N_VALIDATION join exploration (in v1 they were a reserve, which could not
    # form a second validation set of N_VALIDATION families)
    groups = {**{w: "exploration" for w in development}, **{w: "validation_pool" for w in ordered[N_VALIDATION:]}}
    out["exploration_groups"] = dict(sorted(groups.items()))
    out["exploration"] = {w: out["families"][f"{g}:{w}"]["chosen"] for w, g in out["exploration_groups"].items()}
    out["validation"] = {w: out["families"][f"validation_pool:{w}"]["chosen"] for w in ordered[:N_VALIDATION]}
    out["calibration"] = {}
    for words, group_of in ((out["exploration"], out["exploration_groups"]),
                            (out["validation"], {w: "validation_pool" for w in out["validation"]})):
        for w, v in words.items():
            out["calibration"][w] = out["families"][f"{group_of[w]}:{w}"]["variants"][v]["calibration"]
    out["screened"] = {"exploration": sum(v["group"] == "exploration" for v in out["families"].values()),
                       "validation_pool": sum(v["group"] == "validation_pool" for v in out["families"].values())}
    out["enough_exploration"] = len(out["exploration"]) >= MIN_EXPLORATION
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


def calibrated(score, cal):
    if score is None or cal is None or cal.get("half") is None or cal["half"] <= 0:
        return None
    return (score - cal["mid"]) / cal["half"]


def pair_outcomes(arms, layer, calibration):
    """Per clue c, whether the pair qualifies, with every failed condition named. calibration: the family's per-layer
    boundary scale from eligibility (None makes the early probe fail)."""
    p0, p1, cl, sh, nm = (arms.get(a) for a in ("push0", "push1", "clean", "sham", "norm"))
    if any(x is None for x in (p0, p1, cl, sh, nm)):
        return [{"clue": c, "qualifies": False, "reasons": ["missing_arm"]} for c in (0, 1)]
    cal = (calibration or {}).get(str(layer))
    common = []
    if not (sense(p0["preN"]["behaviour"]) == 0 and sense(p1["preN"]["behaviour"]) == 1):
        common.append("early_behaviour")
    c0 = calibrated(p0["preN"]["probe"][str(layer)]["score"], cal)
    c1 = calibrated(p1["preN"]["probe"][str(layer)]["score"], cal)
    if c0 is None or c1 is None or not (c0 > PROBE_THRESHOLD and c1 < -PROBE_THRESHOLD):
        common.append("early_probe")
    if sh != cl:
        common.append("sham_inexact")
    # the clean boundary is unresolved with adequate label mass (E3); the norm arm must be measurable there too and
    # must not resolve it (review round 2, finding 4)
    if any(b["label_mass"] < MIN_MASS for b in nm["preN"]["behaviour"]):
        common.append("norm_early_label_mass")
    elif sense(nm["preN"]["behaviour"]) is not None:
        common.append("norm_resolves_early")
    out = []
    for c in (0, 1):
        when = f"postN{c}"
        reasons = list(common)
        b0, b1 = p0[when]["behaviour"], p1[when]["behaviour"]
        if not (sense(b0) == c and sense(b1) == c):
            reasons.append("late_sense")
        if any(abs(x["margin"] - y["margin"]) > CONVERGE for x, y in zip(b0, b1)):
            reasons.append("late_gap")
        for name, arm in (("clean", cl), ("sham", sh), ("norm", nm)):
            if sense(arm[when]["behaviour"]) != c:
                reasons.append(f"{name}_late")
        out.append({"clue": c, "qualifies": not reasons, "reasons": reasons, "early_probe_calibrated": [c0, c1],
                    "late_gap": max(abs(x["margin"] - y["margin"]) for x, y in zip(b0, b1))})
    return out


def norm_shift(arms):
    cl, nm = arms["clean"]["preN"]["behaviour"], arms["norm"]["preN"]["behaviour"]
    return sum(abs(x["margin"] - y["margin"]) for x, y in zip(nm, cl)) / len(cl)


# ---------------------------------------------------------------------------------------------------- selection

def selection(rows, words, n_layers, calibration):
    """Best (configuration, probe layer) over the exploration families `words`: most qualifying pairs, then most
    families with at least one, then the smallest mean norm shift at the boundary, then list order (configuration,
    then layer)."""
    grouped = arms_by(rows)
    candidates = []
    for i, config in enumerate(configurations(n_layers)):
        key = config_key(config)
        for j, layer in enumerate(selection_layers(n_layers)):
            pairs, fams, shifts = 0, 0, []
            for w in words:
                arms = grouped.get((w, key), {})
                q = sum(o["qualifies"] for o in pair_outcomes(arms, layer, calibration.get(w)))
                pairs += q
                fams += q > 0
                if "clean" in arms and "norm" in arms:
                    shifts.append(norm_shift(arms))
            mean_shift = sum(shifts) / len(shifts) if shifts else math.inf
            candidates.append({"config": config, "layer": layer, "pairs": pairs, "families": fams,
                               "mean_norm_shift": mean_shift, "order": [i, j]})
    best = min(candidates, key=lambda c: (-c["pairs"], -c["families"], c["mean_norm_shift"], c["order"]))
    needed = math.ceil(GATE_SHARE * 2 * len(words))
    checked = instrument(grouped, words, n_layers)
    # the gate cannot pass on a failed instrument; the disposition then names the instrument, not the gate
    return {"exploration_families": list(words), "candidates": candidates, "selected": best, "instrument": checked,
            "gate_needed": needed,
            "gate_passed": checked["ok"] and len(words) >= MIN_EXPLORATION and best["pairs"] >= needed}


def instrument(grouped, words, n_layers):
    """v3's instrument check on the exploration ledger (review round 1, finding 1). In every (family, configuration)
    the sham's readings must equal clean's exactly. The sham and clean differ only in span columns that no later row
    may attend to, so an inexact sham is an implementation or numerical fault whatever the model does with its
    contexts; it is the only instrument failure. Whether each push arm's boundary reading differs from clean's is
    reported descriptively and does not enter `ok`: a working mask may carry an ineffective donor, which is an
    ordinary gate outcome. Counts are [holding, checked]."""
    sham, reach = [0, 0], [0, 0]
    for w in words:
        for config in configurations(n_layers):
            arms = grouped.get((w, config_key(config)), {})
            if "clean" not in arms:
                continue
            if "sham" in arms:
                sham[1] += 1
                sham[0] += arms["sham"] == arms["clean"]
            for a in ("push0", "push1"):
                if a in arms:
                    reach[1] += 1
                    reach[0] += arms[a]["preN"] != arms["clean"]["preN"]
    ok = sham[1] > 0 and sham[0] == sham[1]
    return {"sham_exact": sham, "push_boundary_differs_from_clean": reach, "ok": ok}


# ---------------------------------------------------------------------------------------------------- verdict

def verdict(rows, words, selected, calibration):
    """Pass bar on the validation families: at least PASS_PAIRS qualifying of 2 x N_VALIDATION, and at least one in
    every family; a missing family or arm counts as failed pairs."""
    grouped = arms_by(rows)
    key = config_key(selected["config"])
    per_family = {w: pair_outcomes(grouped.get((w, key), {}), selected["layer"], calibration.get(w)) for w in words}
    pairs = sum(o["qualifies"] for v in per_family.values() for o in v)
    every = all(any(o["qualifies"] for o in v) for v in per_family.values())
    passed = len(words) == N_VALIDATION and pairs >= PASS_PAIRS and every
    return {"families": per_family, "qualifying_pairs": pairs, "pairs": 2 * len(words),
            "every_family": every, "passed": passed}


def allocation(screen):
    """The roles a screen decision assigns: exploration and validation words with their chosen variants."""
    return {"exploration": dict(screen["exploration"]), "validation": dict(screen["validation"])}


def roles_ok(screen, lock):
    """Roles on a fault retry (v2, review round 1, finding 1). With no lock (no history ran in an earlier attempt of
    this protocol), the recomputed allocation stands. With a lock (written by the fault-repair commit after an attempt
    that ran histories), the recomputed allocation must equal it exactly, words and variants, so that no explored
    family becomes validation material and no scored validation family becomes exploration material. v3 adds the lock
    for attempt 2's allocation, which it keeps unchanged (docs/sprint-phase2-v3.md)."""
    return lock is None or allocation(screen) == {"exploration": lock["exploration"], "validation": lock["validation"]}


def disposition(screen, select=None, judged=None, valid=True, roles=True):
    if not valid:
        return "invalid"
    if not roles:
        return "roles_changed_on_retry"
    if not screen["enough_exploration"]:
        return "screen_too_few_exploration_families"
    if select is None:
        return "incomplete"
    if not select.get("instrument", {"ok": True})["ok"]:
        return "masked_instrument_failed"
    if not select["gate_passed"]:
        return "exploration_gate_failed"
    if not screen["enough_validation"]:
        return "screen_too_few_fresh_families"
    if judged is None:
        return "incomplete"
    return "validation_passed" if judged["passed"] else "validation_failed"
