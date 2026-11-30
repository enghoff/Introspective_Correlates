"""Known causal accounts and broken controls for the actual finite reducer."""

from copy import deepcopy
import json
import math

from plan import render
from score import calibration, check_metrics, choice, strict_loads, summarize


def metric(r=0., L=0., mass=.8):
    red = math.log(mass) - math.log1p(math.exp(-L))
    blue = math.log(mass) - math.log1p(math.exp(L))
    return {"r": r, "red_logp": red, "blue_logp": blue, "L": red-blue,
            "mass": math.exp(red)+math.exp(blue), "normalization_residual_nats": 0.}


def fixture(ledger, account="host_selector", wrong_effect=0., mismatch_effect=True):
    rows = {r["id"]: r for r in ledger["rows"]}
    cells = {c["id"]: c for c in ledger["cells"]}
    measured = {}
    for call in ledger["calls"]:
        if call["repeat_of"]:
            measured[call["id"]] = deepcopy(measured[call["repeat_of"]])
            continue
        row = rows[call["row_id"]]
        if call["cell_id"] is None:
            label = row["class"]
            measured[call["id"]] = metric(0. if label is None else (1. if label == 0 else -1.),
                                          0. if row["color_index"] is None else (1.25 if row["color_index"] == 0 else -1.25))
            continue
        c = cells[call["cell_id"]]
        r = 1. if c["expected_class"] == 0 else -1.
        color = c["host_color_index"]
        L = 1.25 if color == 0 else -1.25
        if call["arm"] == "wrong":
            measured[call["id"]] = metric(0. if wrong_effect < 1 else r, (1 if color == 0 else -1)*wrong_effect)
            continue
        if call["arm"] == "mismatch":
            measured[call["id"]] = metric(r,L) if mismatch_effect else metric()
            continue
        if account == "donor_copy" or account == "mixed_suffix" and call["suffix"] == 1:
            L = 1.25 if c["donor_color_index"] == 0 else -1.25
        elif account == "fixed_red":
            L = 1.25
        elif account == "unchanged_host_first":
            L = 1.25 if c["host_order"] == c["host_assignment"] else -1.25
            r = 1.
        elif account == "source_ordinal":
            predicted_class = c["referent"] ^ c["donor_order"]
            predicted_identity = predicted_class ^ c["host_order"]
            L = 1.25 if predicted_identity == c["host_assignment"] else -1.25
            r = 1. if predicted_class == 0 else -1.
        elif account == "unresolved_readout":
            r = 0.
        elif account == "donor_contamination":
            L += .5 if c["donor_color_index"] == 0 else -.5
        elif account == "source_order_contamination":
            L += .5 if c["donor_order"] == 0 else -.5
        mass = .01 if account == "uncovered_disagreement" and c["disagreement"] else .8
        measured[call["id"]] = metric(r,L,mass)
    return measured


def main():
    ledger = render()
    controls = {"sham_exact": 32, "repeat_exact": 4, "branch_exact": 320, "prefix_exact": 48, "host_origin_exact": 580}
    passed = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        passed.append(name)

    def reject(name, operation):
        try:
            operation()
        except (ValueError, TypeError, KeyError):
            passed.append(name)
        else:
            raise AssertionError(name + " accepted")

    positive = summarize(ledger,fixture(ledger),controls)
    check("positive_host_selector_all_four_groups", positive["qualified_groups_out_of_4"] == 4
          and positive["decision"] == "consider_separate_history_specification")
    check("positive_all_crossings_and_order_pairs", all(g["counts"] == {
        "quartets_out_of_8": 8, "disagreement_pairs_out_of_8": 8, "matching_pairs_out_of_8": 8,
        "source_order_pairs_out_of_16": 16} for g in positive["group_results"].values()))
    check("mismatched_identity_selector_is_not_semantic_gate", positive["matched_minus_mismatch_mean_contrasts_nats"] == [0.,0.]
          and all(g["nominal_pairs_out_of_8"] == 8 for g in positive["mismatch_identity_diagnostic"].values()))
    check("inert_mismatch_does_not_change_bridge", summarize(ledger,fixture(ledger,mismatch_effect=False),controls)["decision"] == positive["decision"])
    unresolved_mismatch = fixture(ledger)
    for c in ledger["calls"]:
        if c["arm"] == "mismatch":
            unresolved_mismatch[c["id"]]["r"] = 0.
    diagnostic = summarize(ledger,unresolved_mismatch,controls)
    counts = diagnostic["descriptive_contrast_only_pairs"]
    check("mismatch_contrast_only_is_distinct_from_readout_conjunction",counts["mismatched"]["joint_successes"] == 32
          and counts["mismatched"]["successes_by_suffix"] == [32,32]
          and counts["mismatched"]["eligible_pairs"] == 32
          and sum(g["nominal_pairs_out_of_8"] for g in diagnostic["mismatch_identity_diagnostic"].values()) == 0)
    check("matched_mismatch_contrast_fractions_reported_without_gate",diagnostic["matched_minus_mismatch_contrast_only_joint_fraction"] == 0.
          and diagnostic["matched_minus_mismatch_contrast_only_fractions_by_suffix"] == [0.,0.]
          and diagnostic["decision"] == positive["decision"])
    single_suffix = fixture(ledger)
    for c in ledger["calls"]:
        if c["arm"] == "mismatch" and c["suffix"] == 1:
            single_suffix[c["id"]] = metric(single_suffix[c["id"]]["r"],0.)
    counts = summarize(ledger,single_suffix,controls)["descriptive_contrast_only_pairs"]["mismatched"]
    check("mismatch_per_suffix_and_joint_counts_are_separate",counts["successes_by_suffix"] == [32,0]
          and counts["joint_successes"] == 0 and counts["fractions_by_suffix"] == [1.,0.] and counts["joint_fraction"] == 0.)
    for account in ("donor_copy", "fixed_red", "unchanged_host_first", "source_ordinal", "mixed_suffix",
                    "unresolved_readout", "donor_contamination", "source_order_contamination", "uncovered_disagreement"):
        result = summarize(ledger,fixture(ledger,account),controls)
        check("reject_causal_bypass_"+account, result["qualified_groups_out_of_4"] == 0
              and result["decision"] == "close_failed_validity_bridge")
        if account == "donor_copy":
            check("matching_donor_copy_never_rescues_disagreement", all(g["counts"]["matching_pairs_out_of_8"] == 8
                  and g["counts"]["disagreement_pairs_out_of_8"] == 0 for g in result["group_results"].values()))
        if account == "uncovered_disagreement":
            check("uncovered_assignments_retained", result["coverage_by_arm"]["main"] == {"covered": 128, "eligible": 256})
        if account == "donor_contamination":
            check("host_margin_alone_does_not_rescue_donor_dependence", all(g["counts"]["disagreement_pairs_out_of_8"] == 8
                  and g["counts"]["quartets_out_of_8"] == 0 for g in result["group_results"].values()))
    result = summarize(ledger,fixture(ledger,wrong_effect=1.25),controls)
    check("wrong_location_relational_effect_blocks_specificity", result["qualified_groups_out_of_4"] == 4
          and result["wrong_groups_out_of_4"] == 4 and result["decision"] == "close_failed_validity_bridge")
    result = summarize(ledger,fixture(ledger,wrong_effect=.06),controls)
    check("weak_wrong_location_contrast_blocks_without_pair_success", result["wrong_groups_out_of_4"] == 0
          and min(result["wrong_mean_contrasts_nats"]) > .10 and not result["specificity_passes"])
    for value,label in ((.25,0),(-.25,1),(.249,None),(-.249,None)):
        check("fixed_readout_threshold_"+str(value), choice(value) == label)
    bad = fixture(ledger)
    clear_rows = [r for r in ledger["rows"] if r["partition"] == "calibration"]
    for group in ("cal01","cal02"):
        row = next(r for r in clear_rows if r["group"] == group and (r["order"],r["assignment"],r["referent"]) == (0,0,0))
        for c in ledger["calls"]:
            if c["row_id"] == row["id"]:
                bad[c["id"]]["r"] = 0.
    cal = calibration(ledger,bad)
    check("calibration_stratum_fails_despite_total_and_class_pass", cal["successes"] == 30
          and min(cal["by_class_out_of_16"].values()) == 14 and min(cal["by_cell_out_of_8"].values()) == 6 and not cal["passes"])
    reject("evaluation_after_failed_calibration", lambda: summarize(ledger,bad,controls))
    bad = fixture(ledger)
    bad.pop(next(iter(bad)))
    reject("incomplete_assignment_inventory", lambda: summarize(ledger,bad,controls))
    bad = fixture(ledger)
    bad["unplanned"] = metric()
    reject("extra_assignment_inventory", lambda: summarize(ledger,bad,controls))
    bad = fixture(ledger)
    clear_call = next(c for c in ledger["calls"] if c["phase"] == "calibration_diagnostic")
    bad[clear_call["id"]]["r"] *= -1
    reject("diagnostic_changes_stored_prefix_score", lambda: calibration(ledger,bad))
    for field,value in (("r",True),("r",float("nan")),("mass",.5),("L",.1),("red_logp",.1),
                        ("normalization_residual_nats",1e-9)):
        m = metric()
        m[field] = value
        reject("corrupt_metric_"+field+"_"+str(value), lambda m=m: check_metrics(m))
    reject("boolean_control_count", lambda: summarize(ledger,fixture(ledger),{**controls,"repeat_exact":True}))
    reject("failed_raw_control", lambda: summarize(ledger,fixture(ledger),{**controls,"sham_exact":31}))
    for text in ('{"x":NaN}', '{"x":1,"x":2}', '{"x":Infinity}'):
        reject("strict_json_"+text,lambda text=text: strict_loads(text))
    print(json.dumps({"status":"software_controls_only_no_neural_inference", "count":len(passed),"passed":passed},indent=2))


if __name__ == "__main__":
    main()
