"""Prospective routing estimands and finite decisions, independent of model IO."""

from __future__ import annotations

from collections import Counter
import json
import math

from plan import NUMBERS


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("expected finite non-Boolean number")
    return value


def strict_loads(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f"invalid JSON constant {value}")

    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def exact(left, right):
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


def check_metrics(metrics):
    if set(metrics) != {"r", "pairs", "six_target_mass", "normalization_residual_nats"}:
        raise ValueError("unexpected metric fields")
    number(metrics["r"])
    if type(metrics["pairs"]) is not list or len(metrics["pairs"]) != 3:
        raise ValueError("three fixed inflection pairs required")
    for pair in metrics["pairs"]:
        if set(pair) != {"singular_logp", "plural_logp", "y", "mass"}:
            raise ValueError("unexpected pair fields")
        for value in pair.values():
            number(value)
        singular, plural = pair["singular_logp"], pair["plural_logp"]
        if singular > 0 or plural > 0:
            raise ValueError("positive log probability")
        if pair["y"] != plural - singular:
            raise ValueError("inconsistent agreement margin")
        if pair["mass"] != math.exp(singular) + math.exp(plural):
            raise ValueError("inconsistent pair mass")
    # Use the producer's accumulation algorithm. Python 3.12 builtin sum
    # can differ from sequential += even for three finite positive floats.
    mass = sum(pair["mass"] for pair in metrics["pairs"])
    if number(metrics["six_target_mass"]) != mass or not 0 <= mass <= 1.000000000000001:
        raise ValueError("inconsistent six-target mass")
    if not 0 <= number(metrics["normalization_residual_nats"]) <= 1e-10:
        raise ValueError("normalization failure")


def coverage(metrics):
    check_metrics(metrics)
    return metrics["six_target_mass"] >= 0.10 and all(pair["mass"] >= 0.01 for pair in metrics["pairs"])


def choice(r):
    number(r)
    return "H" if r >= 0.25 else "L" if r <= -0.25 else None


def clear_ok(row, metrics):
    if row["external_controller"] not in ("H", "L"):
        raise ValueError("clear criterion requires external controller")
    controller = row["external_controller"]
    sign = row["n" + controller]
    if type(sign) is not int or sign not in (-1, 1):
        raise ValueError("invalid number coding")
    return coverage(metrics) and choice(metrics["r"]) == controller and all(
        sign * pair["y"] >= 0.30 for pair in metrics["pairs"]
    )


def calibration(rows, measured):
    rows = [row for row in rows if row["partition"] == "calibration"]
    if len(rows) != 32 or len({r["id"] for r in rows}) != 32:
        raise ValueError("incomplete calibration plan")
    marks = {row["id"]: clear_ok(row, measured[row["id"] + ":clean"]) for row in rows}
    groups = sorted({row["group"] for row in rows})
    grouped = {group: sum(marks[row["id"]] for row in rows if row["group"] == group) for group in groups}
    labels = {label: sum(marks[row["id"]] for row in rows if row["external_controller"] == label) for label in ("H", "L")}
    cells = {cell: sum(marks[row["id"]] for row in rows if row["cell"] == cell) for cell, _, _ in NUMBERS}
    total = sum(marks.values())
    return {
        "eligible": 32, "successes": total, "by_group": grouped, "by_label": labels,
        "by_cell": cells, "marks": marks,
        "passes": total >= 28 and min(grouped.values()) >= 6 and min(labels.values()) >= 14 and min(cells.values()) >= 6,
    }


def table(values):
    if set(values) != {cell for cell, _, _ in NUMBERS}:
        raise ValueError("incomplete four-cell table")
    for value in values.values():
        number(value)
    return {
        "cells": values,
        "m": math.fsum(values[cell] for cell, _, _ in NUMBERS) / 4,
        "h": math.fsum(h * values[cell] for cell, h, _ in NUMBERS) / 4,
        "l": math.fsum(l * values[cell] for cell, _, l in NUMBERS) / 4,
        "t": math.fsum(h * l * values[cell] for cell, h, l in NUMBERS) / 4,
    }


def compare(rows, measured, plus, minus):
    if len(rows) != 4 or Counter(row["cell"] for row in rows) != Counter(cell for cell, _, _ in NUMBERS):
        raise ValueError("comparison needs one complete group/context")
    if len({(row["group"], row["context"]) for row in rows}) != 1:
        raise ValueError("mixed comparison group/context")
    by_cell = {row["cell"]: row for row in rows}
    arm_metrics = {
        arm: {cell: measured[by_cell[cell]["id"] + ":" + arm] for cell, _, _ in NUMBERS}
        for arm in (plus, minus)
    }
    for entries in arm_metrics.values():
        for metrics in entries.values():
            check_metrics(metrics)
    aligned = {
        cell: choice(arm_metrics[plus][cell]["r"]) == "H" and choice(arm_metrics[minus][cell]["r"]) == "L"
        for cell, _, _ in NUMBERS
    }
    supported = all(coverage(metrics) for entries in arm_metrics.values() for metrics in entries.values())
    comparisons = []
    for pair_index in range(3):
        upper = table({cell: arm_metrics[plus][cell]["pairs"][pair_index]["y"] for cell, _, _ in NUMBERS})
        lower = table({cell: arm_metrics[minus][cell]["pairs"][pair_index]["y"] for cell, _, _ in NUMBERS})
        differences = {cell: upper["cells"][cell] - lower["cells"][cell] for cell, _, _ in NUMBERS}
        q = (differences["PS"] - differences["SP"]) / 4
        passes = (
            upper["h"] >= 0.15 and lower["l"] >= 0.15
            and abs(upper["l"]) <= 0.05 and abs(lower["h"]) <= 0.05
            and q >= 0.15 and abs(upper["t"]) <= 0.10 and abs(lower["t"]) <= 0.10
            and abs(differences["SS"]) <= 0.10 and abs(differences["PP"]) <= 0.10
        )
        comparisons.append({"plus": upper, "minus": lower, "D": differences, "Q": q, "shape_passes": passes})
    return {
        "plus_arm": plus, "minus_arm": minus, "pairs": comparisons,
        "aligned_cells": aligned, "coverage": supported,
        "passes": all(c["shape_passes"] for c in comparisons) and supported and sum(aligned.values()) >= 3,
    }


def summarize(ledger, measured):
    rows = ledger["rows"]
    expected = {call["id"] for call in ledger["calls"]}
    if set(measured) != expected:
        raise ValueError("incomplete or unplanned calls")
    for metrics in measured.values():
        check_metrics(metrics)
    cal = calibration(rows, measured)
    if not cal["passes"]:
        raise ValueError("evaluation must not follow failed calibration")
    evaluation = [r for r in rows if r["partition"] == "evaluation"]
    groups = sorted({r["group"] for r in evaluation})
    routes = {"a": ("a_plus", "a_minus"), "b": ("b_plus", "b_minus")}
    nuisance = {"irrelevant": ("irrelevant_plus", "irrelevant_minus"), "wrong": ("wrong_plus", "wrong_minus")}
    switches = {}
    clear = {}
    nuisance_results = {}
    for group in groups:
        group_rows = [r for r in evaluation if r["group"] == group]
        ambiguous = [r for r in group_rows if r["context"] == "ambiguous"]
        switches[group] = {name: compare(ambiguous, measured, *arms) for name, arms in routes.items()}
        nuisance_results[group] = {name: compare(ambiguous, measured, *arms) for name, arms in nuisance.items()}
        clear[group] = {}
        for name, arms in routes.items():
            counts = {
                context: sum(clear_ok(row, measured[row["id"] + ":" + arm]) for row in group_rows if row["context"] == context for arm in arms)
                for context in ("higher_only", "lower_only")
            }
            clear[group][name] = {"successes_out_of_8": counts, "passes": min(counts.values()) >= 7}
    route_counts = {name: sum(switches[group][name]["passes"] for group in groups) for name in routes}
    joint = sum(all(switches[group][name]["passes"] for name in routes) for group in groups)
    routing = min(route_counts.values()) >= 3 and joint >= 3
    clear_counts = {name: sum(clear[group][name]["passes"] for group in groups) for name in routes}
    nuisance_means = {
        name: [math.fsum(nuisance_results[group][name]["pairs"][i]["Q"] for group in groups) / 4 for i in range(3)]
        for name in nuisance
    }
    specificity = (
        min(clear_counts.values()) >= 3
        and not any(result["passes"] for group in nuisance_results.values() for result in group.values())
        and all(abs(q) <= 0.05 for means in nuisance_means.values() for q in means)
    )
    readout_counts = {}
    for row in evaluation:
        for arm in ("clean", "sham", *[a for pair in (*routes.values(), *nuisance.values()) for a in pair]):
            key = row["context"] + ":" + arm
            counts = readout_counts.setdefault(key, {"H": 0, "L": 0, "unresolved": 0})
            label = choice(measured[row["id"] + ":" + arm]["r"])
            counts[label or "unresolved"] += 1
    return {
        "calibration": cal, "evaluation_groups": len(groups), "route_successes_out_of_4": route_counts,
        "joint_successes_out_of_4": joint, "routing_passes": routing,
        "clear_successes_out_of_4": clear_counts, "nuisance_mean_Q": nuisance_means,
        "specificity_passes": specificity,
        "readout_counts_by_context_arm": readout_counts,
        "switches": switches, "clear": clear, "nuisance": nuisance_results,
        "decision": ("specify_further_semantic_validity_only" if specificity else "operational_routing_attachment_pending") if routing else "close_failed_validity_bridge",
        "natural_attachment_qualified": False, "histories_qualified": False, "reports_tested": False,
    }
