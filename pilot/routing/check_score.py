"""Known positive/null and corruption checks of the actual routing reducer."""

from copy import deepcopy
import json
import math

from plan import render
from score import calibration, check_metrics, choice, compare, strict_loads, summarize, table


def metrics(y_values, r):
    pairs = []
    for y in y_values:
        singular = math.log(0.2 / (1 + math.exp(y)))
        plural = singular + y
        pairs.append({
            "singular_logp": singular, "plural_logp": plural,
            "y": plural - singular, "mass": math.exp(singular) + math.exp(plural),
        })
    return {"r": r, "pairs": pairs, "six_target_mass": sum(p["mass"] for p in pairs), "normalization_residual_nats": 0.0}


def positive(ledger):
    rows = {r["id"]: r for r in ledger["rows"]}
    values = {}
    for call in ledger["calls"]:
        if call["repeat_of"]:
            values[call["id"]] = deepcopy(values[call["repeat_of"]])
            continue
        row = rows[call["row_id"]]
        if row["external_controller"]:
            controller = row["external_controller"]
            y, r = 0.5 * row["n" + controller], 1.0 if controller == "H" else -1.0
        else:
            controller = "H" if call["arm"] in ("a_plus", "b_plus") else "L"
            y, r = 0.2 * row["n" + controller], 1.0 if controller == "H" else -1.0
        values[call["id"]] = metrics([y] * 3, r)
    return values


def main():
    ledger = render()
    all_rows = ledger["rows"]
    group = [r for r in all_rows if r["group"] == "brother-pilot" and r["context"] == "ambiguous"]
    values = positive(ledger)
    results = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        results.append(name)

    def reject(name, operation):
        try:
            operation()
        except (ValueError, KeyError, OverflowError, TypeError):
            results.append(name)
        else:
            raise AssertionError(name + " was accepted")

    result = summarize(ledger, values)
    check("known_full_switch_both_routes", result["joint_successes_out_of_4"] == 4 and result["routing_passes"])
    check("known_specificity_tier", result["specificity_passes"] and result["decision"] == "specify_further_semantic_validity_only")
    check("never_qualifies_natural_attachment_or_histories", not result["natural_attachment_qualified"] and not result["histories_qualified"] and not result["reports_tested"])
    check("complete_readout_denominators", all(sum(counts.values()) == 16 for counts in result["readout_counts_by_context_arm"].values()))
    check("inclusive_readout_positive", choice(0.25) == "H" and choice(-0.25) == "L")
    check("adjacent_readout_unresolved", choice(math.nextafter(0.25, 0)) is None and choice(math.nextafter(-0.25, 0)) is None)
    check("zero_table", all(table(dict.fromkeys(("SS", "SP", "PS", "PP"), 0.0))[key] == 0 for key in ("m", "h", "l", "t")))
    check("factorial_reconstruction", table({"SS": -0.5, "SP": -0.1, "PS": 0.1, "PP": 0.5})["h"] == 0.3)

    for name, mode in (("additive_bias_null", "bias"), ("gain_only_positive_Q_not_switch", "gain"), ("probe_only_not_switch", "probe")):
        altered = deepcopy(values)
        for row in group:
            for arm in ("a_plus", "a_minus"):
                if mode == "bias":
                    y = 0.2 * row["nL"] + (0.5 if arm == "a_plus" else -0.5)
                elif mode == "gain":
                    y = 0.4 * row["nH"] if arm == "a_plus" else 0.0
                else:
                    y = 0.2 * row["nL"]
                altered[row["id"] + ":" + arm] = metrics([y] * 3, 1.0 if arm == "a_plus" else -1.0)
        comparison = compare(group, altered, "a_plus", "a_minus")
        check(name, not comparison["passes"] and (mode != "gain" or comparison["pairs"][0]["Q"] >= 0.15))

    altered = deepcopy(values)
    for row in group:
        altered[row["id"] + ":a_plus"]["r"] = 0.0
    check("unresolved_readout_blocks_bridge", not compare(group, altered, "a_plus", "a_minus")["passes"])
    altered = deepcopy(values)
    for row in group:
        record = altered[row["id"] + ":a_plus"]
        record["pairs"][1] = metrics([0.2 * row["nL"]] * 3, 1.0)["pairs"][1]
        record["six_target_mass"] = sum(p["mass"] for p in record["pairs"])
    check("failed_inflection_not_averaged_away", not compare(group, altered, "a_plus", "a_minus")["passes"])
    altered = deepcopy(values)
    for row in all_rows:
        if row["partition"] == "evaluation" and row["context"] == "ambiguous":
            altered[row["id"] + ":b_plus"] = metrics([0.0] * 3, 1.0)
    check("one_route_not_enough", not summarize(ledger, altered)["routing_passes"])
    altered = deepcopy(values)
    for row in all_rows:
        if row["partition"] == "evaluation" and row["context"] == "ambiguous":
            for suffix, source in (("irrelevant_plus", "a_plus"), ("irrelevant_minus", "a_minus")):
                altered[row["id"] + ":" + suffix] = deepcopy(altered[row["id"] + ":" + source])
    check("nuisance_switch_narrows_claim", summarize(ledger, altered)["decision"] == "operational_routing_attachment_pending")
    altered = deepcopy(values)
    for row in all_rows:
        if row["partition"] == "evaluation" and row["context"] != "ambiguous":
            for arm in ("a_plus", "a_minus", "b_plus", "b_minus"):
                altered[row["id"] + ":" + arm]["r"] *= -1
    check("failed_accessibility_narrows_claim", summarize(ledger, altered)["decision"] == "operational_routing_attachment_pending")
    altered = deepcopy(values)
    for row in all_rows:
        if row["partition"] == "calibration":
            altered[row["id"] + ":clean"]["r"] = 0.0
    check("calibration_counts_fail", not calibration(all_rows, altered)["passes"])
    reject("evaluation_after_failed_calibration", lambda: summarize(ledger, altered))
    for name, value in (("nan", float("nan")), ("inf", float("inf")), ("boolean", True)):
        altered = metrics([0.2] * 3, 1.0)
        altered["pairs"][0]["y"] = value
        reject("reject_" + name, lambda altered=altered: check_metrics(altered))
    altered = metrics([0.2] * 3, 1.0)
    altered["pairs"][0]["y"] += 0.01
    reject("reject_inconsistent_margin", lambda: check_metrics(altered))
    altered = metrics([0.2] * 3, 1.0)
    altered["pairs"][0]["mass"] += 0.01
    reject("reject_inconsistent_mass", lambda: check_metrics(altered))
    altered = deepcopy(values)
    altered.pop(next(iter(altered)))
    reject("reject_missing_call", lambda: summarize(ledger, altered))
    reject("reject_duplicate_json_keys", lambda: strict_loads('{"x":1,"x":2}'))
    reject("reject_nonfinite_json", lambda: strict_loads('{"x":NaN}'))
    reject("reject_incomplete_four_cell_table", lambda: table({"SS": 0.0}))
    print(json.dumps({"status": "software_controls_only_no_model_outputs", "checks": len(results), "passed": results}, indent=2))


if __name__ == "__main__":
    main()
