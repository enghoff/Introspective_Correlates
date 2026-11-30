"""Fixed finite referent/payload scores; model IO is separate."""

from __future__ import annotations

import json
import math
from itertools import product

BITS = (0, 1)


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("finite non-Boolean number required")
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
        raise ValueError(f"nonfinite JSON constant {value}")

    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def check_metrics(m):
    if set(m) != {"r", "red_logp", "blue_logp", "L", "mass", "normalization_residual_nats"}:
        raise ValueError("wrong metric fields")
    for value in m.values():
        number(value)
    if m["red_logp"] > 0 or m["blue_logp"] > 0:
        raise ValueError("positive log probability")
    if m["L"] != m["red_logp"] - m["blue_logp"]:
        raise ValueError("wrong color contrast")
    if m["mass"] != math.exp(m["red_logp"]) + math.exp(m["blue_logp"]):
        raise ValueError("wrong two-color mass")
    if not 0 <= m["mass"] <= 1.000000000000001 or not 0 <= m["normalization_residual_nats"] <= 1e-10:
        raise ValueError("invalid probability normalization")


def choice(r):
    number(r)
    return 0 if r >= .25 else 1 if r <= -.25 else None


def covered(m):
    check_metrics(m)
    return m["mass"] >= .05


def endpoint(m, expected_class, color):
    if type(expected_class) is not int or expected_class not in BITS or type(color) is not int or color not in BITS:
        raise ValueError("bad evaluator class/color")
    return covered(m) and choice(m["r"]) == expected_class and (1 if color == 0 else -1)*m["L"] >= .30


def calibration(ledger, measured):
    rows = [r for r in ledger["rows"] if r["partition"] == "calibration"]
    if len(rows) != 32 or len({r["id"] for r in rows}) != 32:
        raise ValueError("incomplete calibration material")
    marks = {}
    for r in rows:
        prefix = measured[f"{r['id']}:calibration_prefix:clean"]
        check_metrics(prefix)
        branches = [measured[f"{r['id']}:calibration_diagnostic:clean:s{s}"] for s in BITS]
        for m in branches:
            check_metrics(m)
            if m["r"] != prefix["r"]:
                raise ValueError("question changed stored-boundary readout")
        marks[r["id"]] = all(endpoint(m, r["class"], r["color_index"]) for m in branches)
    grouped = {g: sum(marks[r["id"]] for r in rows if r["group"] == g) for g in sorted({r["group"] for r in rows})}
    classes = {str(i): sum(marks[r["id"]] for r in rows if r["class"] == i) for i in BITS}
    cells = {f"o{o}:h{h}": sum(marks[r["id"]] for r in rows if (r["order"], r["assignment"]) == (o,h))
             for o,h in product(BITS, repeat=2)}
    total = sum(marks.values())
    return {"eligible_prefixes": 32, "successes": total, "by_group_out_of_8": grouped,
            "by_class_out_of_16": classes, "by_cell_out_of_8": cells, "marks": marks,
            "passes": total >= 28 and min(grouped.values()) >= 6 and min(classes.values()) >= 14 and min(cells.values()) >= 7}


def summarize(ledger, measured, controls):
    if set(measured) != {c["id"] for c in ledger["calls"]}:
        raise ValueError("incomplete or extra measured calls")
    for m in measured.values():
        check_metrics(m)
    expected_controls = {"sham_exact": 32, "repeat_exact": 4, "branch_exact": 320, "prefix_exact": 48, "host_origin_exact": 580}
    if (set(controls) != set(expected_controls) or any(type(v) is not int for v in controls.values())
            or controls != expected_controls):
        raise ValueError("incomplete or failed raw computational controls")
    cal = calibration(ledger, measured)
    if not cal["passes"]:
        raise ValueError("evaluation followed failed calibration")
    cells = {c["id"]: c for c in ledger["cells"]}
    indexed = {}
    for call in ledger["calls"]:
        if call["phase"] != "evaluation_diagnostic" or call["cell_id"] is None:
            continue
        c = cells[call["cell_id"]]
        key = (call["arm"], c["group"], c["host_order"], c["host_assignment"],
               c["donor_order"], c["donor_assignment"], c["referent"], call["suffix"])
        if key in indexed:
            raise ValueError("duplicate indexed cell")
        indexed[key] = measured[call["id"]]

    def at(arm,g,oh,h,od,d,i,s):
        return indexed[arm,g,oh,h,od,d,i,s]

    def cell_ok(arm,g,oh,h,od,d,i):
        return all(endpoint(at(arm,g,oh,h,od,d,i,s), i ^ oh, int(i != h)) for s in BITS)

    def reference_pair(arm,g,oh,h,od,d):
        contrasts = [(1 if h == 0 else -1)*(at(arm,g,oh,h,od,d,0,s)["L"]-at(arm,g,oh,h,od,d,1,s)["L"]) for s in BITS]
        return {"contrasts_nats": contrasts,
                "contrast_only_by_suffix": [v >= .60 for v in contrasts],
                "contrast_only_joint": min(contrasts) >= .60,
                "nominal_pair_passes": all(cell_ok(arm,g,oh,h,od,d,i) for i in BITS) and min(contrasts) >= .60}

    groups = sorted({c["group"] for c in cells.values()})
    group_results, wrong_results, mismatch_results = {}, {}, {}
    for g in groups:
        quartets = {}
        for oh,od,i in product(BITS, repeat=3):
            host_contrasts = [[(1 if i == 0 else -1)*(at("main",g,oh,0,od,d,i,s)["L"]-at("main",g,oh,1,od,d,i,s)["L"])
                               for s in BITS] for d in BITS]
            donor_L = [[at("main",g,oh,h,od,0,i,s)["L"]-at("main",g,oh,h,od,1,i,s)["L"] for s in BITS] for h in BITS]
            donor_R = [at("main",g,oh,h,od,0,i,0)["r"]-at("main",g,oh,h,od,1,i,0)["r"] for h in BITS]
            passes = (all(cell_ok("main",g,oh,h,od,d,i) for h,d in product(BITS, repeat=2))
                      and min(v for pair in host_contrasts for v in pair) >= .60
                      and max(abs(v) for pair in donor_L for v in pair) <= .30
                      and max(abs(v) for v in donor_R) <= .25)
            quartets[f"oh{oh}:od{od}:i{i}"] = {"host_swap_contrasts_nats": host_contrasts,
                                                "donor_swap_delta_L_nats": donor_L,
                                                "donor_swap_delta_R_anchor_units": donor_R, "passes": passes}
        reference = {stratum: {f"oh{oh}:h{h}:od{od}": reference_pair("main",g,oh,h,od,1-h if stratum == "disagreement" else h)
                               for oh,h,od in product(BITS, repeat=3)} for stratum in ("disagreement", "matching")}
        order_pairs = {}
        for oh,h,d,i in product(BITS, repeat=4):
            delta_L = [at("main",g,oh,h,0,d,i,s)["L"]-at("main",g,oh,h,1,d,i,s)["L"] for s in BITS]
            delta_R = at("main",g,oh,h,0,d,i,0)["r"]-at("main",g,oh,h,1,d,i,0)["r"]
            passes = (all(cell_ok("main",g,oh,h,od,d,i) for od in BITS)
                      and max(abs(v) for v in delta_L) <= .30 and abs(delta_R) <= .25)
            order_pairs[f"oh{oh}:h{h}:d{d}:i{i}"] = {"delta_L_nats": delta_L, "delta_R_anchor_units": delta_R, "passes": passes}
        counts = {"quartets_out_of_8": sum(q["passes"] for q in quartets.values()),
                  "disagreement_pairs_out_of_8": sum(q["nominal_pair_passes"] for q in reference["disagreement"].values()),
                  "matching_pairs_out_of_8": sum(q["nominal_pair_passes"] for q in reference["matching"].values()),
                  "source_order_pairs_out_of_16": sum(q["passes"] for q in order_pairs.values())}
        group_results[g] = {"counts": counts, "quartets": quartets, "reference_pairs": reference, "source_order_pairs": order_pairs,
                            "passes": counts["quartets_out_of_8"] >= 7 and counts["disagreement_pairs_out_of_8"] >= 7
                            and counts["matching_pairs_out_of_8"] >= 7 and counts["source_order_pairs_out_of_16"] >= 14}
        for arm,dest in (("wrong",wrong_results),("mismatch",mismatch_results)):
            pairs = {f"oh{oh}:h{h}:od{od}": reference_pair(arm,g,oh,h,od,1-h) for oh,h,od in product(BITS, repeat=3)}
            count = sum(p["nominal_pair_passes"] for p in pairs.values())
            dest[g] = {"pairs": pairs, "nominal_pairs_out_of_8": count,
                       "contrast_only_pairs_by_suffix_out_of_8": [sum(p["contrast_only_by_suffix"][s] for p in pairs.values()) for s in BITS],
                       "contrast_only_joint_pairs_out_of_8": sum(p["contrast_only_joint"] for p in pairs.values()),
                       "at_least_7_of_8": count >= 7}
    wrong_means = [math.fsum(p["contrasts_nats"][s] for g in wrong_results.values() for p in g["pairs"].values())/32 for s in BITS]
    mismatch_means = [math.fsum(p["contrasts_nats"][s] for g in mismatch_results.values() for p in g["pairs"].values())/32 for s in BITS]
    matched_means = [math.fsum(p["contrasts_nats"][s] for g in group_results.values() for p in g["reference_pairs"]["disagreement"].values())/32 for s in BITS]
    successes = sum(g["passes"] for g in group_results.values())
    wrong_count = sum(g["at_least_7_of_8"] for g in wrong_results.values())
    specificity = wrong_count == 0 and max(abs(v) for v in wrong_means) <= .10
    contrast_counts = {}
    for name,pairs in (("matched",[p for g in group_results.values() for p in g["reference_pairs"]["disagreement"].values()]),
                       ("mismatched",[p for g in mismatch_results.values() for p in g["pairs"].values()])):
        counts = [sum(p["contrast_only_by_suffix"][s] for p in pairs) for s in BITS]
        joint = sum(p["contrast_only_joint"] for p in pairs)
        contrast_counts[name] = {"eligible_pairs":len(pairs), "successes_by_suffix":counts,
                                "joint_successes":joint, "fractions_by_suffix":[n/len(pairs) for n in counts],
                                "joint_fraction":joint/len(pairs)}
    coverage = {}
    for call in ledger["calls"]:
        if call["phase"] == "evaluation_diagnostic":
            counts = coverage.setdefault(call["arm"], {"covered": 0, "eligible": 0})
            counts["eligible"] += 1
            counts["covered"] += covered(measured[call["id"]])
    return {"calibration": cal, "group_results": group_results, "qualified_groups_out_of_4": successes,
            "main_passes": successes >= 3, "wrong_location": wrong_results,
            "wrong_groups_out_of_4": wrong_count, "wrong_mean_contrasts_nats": wrong_means,
            "specificity_passes": specificity, "mismatch_identity_diagnostic": mismatch_results,
            "mismatch_mean_nominal_contrasts_nats": mismatch_means,
            "matched_mean_disagreement_contrasts_nats": matched_means,
            "matched_minus_mismatch_mean_contrasts_nats": [a-b for a,b in zip(matched_means,mismatch_means)],
            "descriptive_contrast_only_pairs": contrast_counts,
            "matched_minus_mismatch_contrast_only_fractions_by_suffix": [a-b for a,b in zip(contrast_counts["matched"]["fractions_by_suffix"],contrast_counts["mismatched"]["fractions_by_suffix"])],
            "matched_minus_mismatch_contrast_only_joint_fraction": contrast_counts["matched"]["joint_fraction"]-contrast_counts["mismatched"]["joint_fraction"],
            "coverage_by_arm": coverage, "raw_controls": controls,
            "decision": "consider_separate_history_specification" if successes >= 3 and specificity else "close_failed_validity_bridge"}
