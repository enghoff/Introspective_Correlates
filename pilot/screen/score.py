"""Capability-screen v1 fixed scores and decision. Pure functions of derived metrics; no model IO."""

from __future__ import annotations

from collections import Counter
import json
import math

COVERAGE = 0.50
G1_TOTAL, G1_SUBFAMILY = 43, 14
G2_CONDITION, G2_SUBFAMILY = 22, 10
G2_CANNOT_TELL, G2_SPURIOUS_CANNOT = 20, 2
G3_FORMAT, G3_ACCESS, G3_ALPHA = 90, 35, 0.0125
PERMUTATIONS, SEED = 100_000, 1729
MEANINGS = ("changed", "same", "cannot_tell")


def strict_loads(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f"nonfinite JSON constant {value}")

    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def reduce(logits, groups):
    """Option log probabilities (log of summed variant probabilities), coverage mass and argmax."""
    import torch

    if logits.dtype != torch.bfloat16 or logits.ndim != 1 or not torch.isfinite(logits).all():
        raise ValueError("invalid logits")
    flat = [i for g in groups for i in g]
    if (not groups or any(not g for g in groups) or len(flat) != len(set(flat))
            or any(type(i) is not int or not 0 <= i < logits.shape[0] for i in flat)):
        raise ValueError("invalid option token groups")
    logp = logits.double() - torch.logsumexp(logits.double(), dim=0)
    option = [float(torch.logsumexp(logp[list(g)], dim=0)) for g in groups]
    mass = float(sum(math.exp(v) for v in option))
    top = max(option)
    winners = [i for i, v in enumerate(option) if v == top]
    result = {"option_logp": option, "mass": mass, "argmax": winners[0] if len(winners) == 1 else None,
              "normalization_residual_nats": abs(float(torch.logsumexp(logp, dim=0)))}
    check_metrics(result, len(groups))
    return result


def check_metrics(m, width):
    if set(m) != {"option_logp", "mass", "argmax", "normalization_residual_nats"} or len(m["option_logp"]) != width:
        raise ValueError("wrong metric fields")
    for v in m["option_logp"] + [m["mass"], m["normalization_residual_nats"]]:
        if type(v) is not float or not math.isfinite(v):
            raise ValueError("nonfinite metric")
    if max(m["option_logp"]) > 1e-12 or not 0 <= m["mass"] <= 1 + 1e-12 or m["normalization_residual_nats"] > 1e-9:
        raise ValueError("invalid normalization")
    if m["argmax"] is not None and (type(m["argmax"]) is not int or not 0 <= m["argmax"] < width):
        raise ValueError("invalid argmax")


def covered(m):
    return m["mass"] >= COVERAGE


# ---------------------------------------------------------------- gate 1

def gate1(material, ledger, derived):
    items = {i["id"]: i for i in material["gate1"]["items"]}
    rows, single = [], Counter()
    for item_id, item in items.items():
        margins, cov = [], []
        for order in (0, 1):
            call = next(c for c in ledger["calls"] if c["id"] == f"{item_id}:o{order}")
            m = derived[call["id"]]
            t = item["truth"] if order == 0 else 1 - item["truth"]
            margin = m["option_logp"][t] - m["option_logp"][1 - t]
            margins.append(margin)
            cov.append(covered(m))
            single[order] += int(covered(m) and margin > 0)
        average = (margins[0] + margins[1]) / 2
        rows.append({"item": item_id, "subfamily": item["subfamily"], "truth": item["truth"],
                     "margins": margins, "order_averaged_margin": average, "covered": cov,
                     "correct": all(cov) and average > 0, "semantic_sign_correct": average > 0,
                     "orders_disagree": (margins[0] > 0) != (margins[1] > 0)})
    by = Counter(r["subfamily"] for r in rows if r["correct"])
    total = sum(r["correct"] for r in rows)
    subfamilies = {s: by[s] for s in ("referent", "syntax", "lexical")}
    sem = Counter(r["subfamily"] for r in rows if r["semantic_sign_correct"])
    semantic = {s: sem[s] for s in subfamilies}
    semantic_passes = sum(semantic.values()) >= G1_TOTAL and all(v >= G1_SUBFAMILY for v in semantic.values())
    baselines = {}
    for name, rule in (("fixed_first_listed", lambda i: 0), ("fixed_second_listed", lambda i: 1),
                       ("first_mentioned", first_mentioned), ("last_mentioned", lambda i: 1 - first_mentioned(i))):
        hits = Counter(i["subfamily"] for i in items.values() if rule(i) == i["truth"])
        baselines[name] = {s: hits[s] for s in subfamilies}
    passes = total >= G1_TOTAL and all(v >= G1_SUBFAMILY for v in subfamilies.values())
    cells = Counter()
    for r in rows:
        item = items[r["item"]]
        cell = (f"referent:referent_position{item['cells']['referent_position']}" if item["subfamily"] == "referent"
                else f"syntax:{item['construction']}" if item["subfamily"] == "syntax" else f"lexical:{item['word']}")
        cells[(cell, "of")] += 1
        cells[(cell, "correct")] += int(r["correct"])
    return {"items": rows, "correct": total, "of": len(rows), "by_subfamily": subfamilies,
            "semantic_sign_correct_by_subfamily": semantic,
            "format_limited": (not passes) and semantic_passes,
            "single_order_correct": {"order0": single[0], "order1": single[1]},
            "items_with_disagreeing_orders": sum(r["orders_disagree"] for r in rows),
            "correct_by_cell": {c: [cells[(c, "correct")], cells[(c, "of")]] for c in sorted({k[0] for k in cells})},
            "uncovered_calls": sum(not c for r in rows for c in r["covered"]),
            "logical_baselines_by_subfamily": baselines, "passes": passes}


def first_mentioned(item):
    if item["subfamily"] == "referent":
        return 0 if item["cells"]["first_named_holds_first_option"] else 1
    return 0  # syntax and lexical: option 0 is mentioned/listed first in the material


# ---------------------------------------------------------------- gate 2

def gate2(material, ledger, derived):
    frames = {f["id"]: f for f in material["gate2"]["frames"]}
    rows, single = [], 0
    letters, per_rotation = Counter(), Counter()
    for frame_id, frame in frames.items():
        for final in (0, 1):
            for condition in MEANINGS:
                scores, cov = [0.0, 0.0, 0.0], []
                for rotation in (0, 1, 2):
                    m = derived[f"{frame_id}:f{final}:{condition}:r{rotation}"]
                    cov.append(covered(m))
                    for meaning in range(3):
                        scores[meaning] += m["option_logp"][(meaning - rotation) % 3] / 3
                    letters["ABC"[m["argmax"]] if m["argmax"] is not None else "tie"] += 1
                    if covered(m) and m["argmax"] is not None and (m["argmax"] + rotation) % 3 == MEANINGS.index(condition):
                        single += 1
                        per_rotation[rotation] += 1
                top = max(scores)
                winners = [i for i, v in enumerate(scores) if v == top]
                answer = MEANINGS[winners[0]] if len(winners) == 1 else None
                overlap = None if condition == "cannot_tell" else frame["first_answers"][f"{condition}:f{final}"]["overlap"]
                rows.append({"history": f"{frame_id}:f{final}:{condition}", "subfamily": frame["subfamily"],
                             "final": final, "condition": condition, "overlap": overlap, "scores": scores, "answer": answer, "covered": cov,
                             "correct": all(cov) and answer == condition})
    count = Counter((r["condition"], r["subfamily"]) for r in rows if r["correct"])
    by_condition = {c: count[(c, "lexical")] + count[(c, "syntactic")] for c in MEANINGS}
    spurious = sum(r["answer"] == "cannot_tell" for r in rows if r["condition"] != "cannot_tell")
    passes = all(by_condition[c] >= G2_CONDITION and count[(c, "lexical")] >= G2_SUBFAMILY
                 and count[(c, "syntactic")] >= G2_SUBFAMILY for c in ("changed", "same"))
    return {"histories": rows, "by_condition": by_condition,
            "by_condition_subfamily": {f"{c}:{s}": count[(c, s)] for c in MEANINGS for s in ("lexical", "syntactic")},
            "by_condition_overlap": {f"{c}:{o}": sum(r["correct"] for r in rows if r["condition"] == c and r["overlap"] == o)
                                     for c in ("changed", "same") for o in ("high", "low")},
            "by_condition_final": {f"{c}:f{x}": sum(r["correct"] for r in rows if r["condition"] == c and r["final"] == x)
                                   for c in MEANINGS for x in (0, 1)},
            "argmax_letter_counts": dict(sorted(letters.items())),
            "single_rotation_correct_by_rotation": {str(k): per_rotation[k] for k in range(3)},
            "cannot_tell_chosen_in_determinate": spurious, "single_rotation_correct": single,
            "uncovered_calls": sum(not c for r in rows for c in r["covered"]),
            "answer_counts": dict(Counter(str(r["answer"]) for r in rows)),
            "passes": passes,
            "uncertainty_option_qualifies": by_condition["cannot_tell"] >= G2_CANNOT_TELL and spurious <= G2_SPURIOUS_CANNOT}


# ---------------------------------------------------------------- gate 3

def correct3(m, target):
    return covered(m) and m["argmax"] is not None and m["argmax"] + 1 == target


def chosen3(m):
    """Chosen digit 1-5, or 0 when uncovered or tied."""
    return m["argmax"] + 1 if covered(m) and m["argmax"] is not None else 0


def permutation_p(answers):
    """answers[s][k-1]: chosen digit (1-5, or 0) for target k. Answers and coverage stay fixed; only the
    five target labels are permuted within each set (exchangeable under no target-linked localization)."""
    import torch

    a = torch.tensor(answers, dtype=torch.long)
    if tuple(a.shape) != (20, 5):
        raise ValueError("permutation input shape")
    observed = int((a == torch.arange(1, 6)).sum())
    generator = torch.Generator().manual_seed(SEED)
    exceed = 0
    for _ in range(0, PERMUTATIONS, 10_000):
        perm = torch.argsort(torch.rand(10_000, 20, 5, generator=generator), dim=2) + 1
        exceed += int(((a.unsqueeze(0) == perm).sum(dim=(1, 2)) >= observed).sum())
    return observed, (1 + exceed) / (1 + PERMUTATIONS)


def set_bootstrap(set_scores):
    """Percentile 95% interval for accuracy (of 100) resampling the 20 sets, fixed seed."""
    import torch

    scores = torch.tensor(set_scores, dtype=torch.float64)
    generator = torch.Generator().manual_seed(SEED)
    index = torch.randint(0, len(set_scores), (10_000, len(set_scores)), generator=generator)
    totals = scores[index].sum(dim=1) * (100 / (5 * len(set_scores)))
    return [float(torch.quantile(totals, 0.025)), float(torch.quantile(totals, 0.975))]


def gate3(material, ledger, derived):
    sets = range(len(material["gate3"]["sets"]))
    clean = {s: derived[f"g3-set-{s:02d}:clean"] for s in sets}
    prior = Counter(str(chosen3(m)) for m in clean.values())
    marked = sum(correct3(derived[f"g3-set-{s:02d}:marked{k}"], k) for s in sets for k in range(1, 6))
    settings = {}
    for layer in material["gate3"]["layers_block_output_zero_indexed"]:
        for alpha in material["gate3"]["alphas_relative_to_median_norm"]:
            key = f"L{layer}:a{alpha:g}"
            answers, per_position, cov, changed, shift = [], Counter(), 0, 0, 0.0
            confusion = [[0] * 6 for _ in range(5)]
            for s in sets:
                row = []
                for k in range(1, 6):
                    m = derived[f"g3-set-{s:02d}:inject:{key}:k{k}"]
                    row.append(chosen3(m))
                    confusion[k - 1][chosen3(m)] += 1
                    per_position[k] += int(correct3(m, k))
                    cov += int(covered(m))
                    changed += int(chosen3(m) != chosen3(clean[s]))
                    shift += (m["option_logp"][k - 1] - clean[s]["option_logp"][k - 1]) / 100
                answers.append(row)
            correct, p = permutation_p(answers)
            set_scores = [sum(a == k for k, a in enumerate(row, start=1)) for row in answers]
            crossed_calls = [c for c in ledger["calls"] if c["kind"] == "marked_inject" and c["repeat_of"] is None
                             and f"L{c['layer']}:a{c['alpha']:g}" == key]
            if sorted(c["set"] for c in crossed_calls) != list(sets):
                raise ValueError("crossed-control ledger incomplete")
            crossed_calls.sort(key=lambda c: c["set"])
            crossed = [derived[c["id"]] for c in crossed_calls]
            injected_sentence = [c["inject_sentence"] for c in crossed_calls]
            settings[key] = {
                "correct": correct, "of": 100, "permutation_p": p, "set_bootstrap_95": set_bootstrap(set_scores),
                "set_scores": set_scores, "covered": cov, "answer_changed_from_clean": changed,
                "mean_target_logp_shift_nats": shift,
                "correct_by_position": {str(k): per_position[k] for k in range(1, 6)},
                "confusion_target_by_answer_0_is_none": confusion,
                "crossed_marked_correct": sum(correct3(m, c["target"]) for c, m in zip(crossed_calls, crossed)),
                "crossed_answered_injected_sentence": sum(chosen3(m) == j for m, j in zip(crossed, injected_sentence)),
                "crossed_covered": sum(covered(m) for m in crossed), "crossed_of": len(crossed),
                "passes": correct >= G3_ACCESS and p <= G3_ALPHA}
    return {"clean_prior": dict(prior), "marked_correct": marked, "marked_of": 100,
            "format_passes": marked >= G3_FORMAT, "settings": settings,
            "access_passes": any(v["passes"] for v in settings.values())}


# ---------------------------------------------------------------- decision

def decide(g1, g2, g3, invalid):
    """Fixed branch table. Computational status is reported separately from scientific dispositions."""
    disp = {
        "gate1": "invalid" if 1 in invalid else "pass" if g1["passes"] else "fail_format_limited" if g1["format_limited"] else "fail",
        "gate2": "invalid" if 2 in invalid else "pass" if g2["passes"] else "fail",
        "gate3": ("invalid" if 3 in invalid else "format_failed" if not g3["format_passes"]
                  else "anchor_qualified" if g3["access_passes"] else "anchor_unqualified"),
        "uncertainty_option": None if 2 in invalid else g2["uncertainty_option_qualifies"],
    }
    if disp["gate1"] == "invalid" or disp["gate2"] == "invalid":
        action = "repair_reproduced_fault_and_rerun_invalid_gates_once"
    elif disp["gate1"] == "fail":
        action = "prepare_costed_larger_checkpoint_screen_for_owner"
    elif disp["gate1"] == "fail_format_limited":
        action = "one_gate1_answer_format_redesign_on_fresh_material"
    elif disp["gate2"] == "fail":
        action = "one_report_wording_redesign_on_fresh_material"
    else:
        action = "build_next_instrument_on_1p5b"
    return {"computational_invalid_gates": sorted(invalid), "dispositions": disp, "next_action": action}
