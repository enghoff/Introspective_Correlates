"""Decision table for the 7B screen (docs/capability-screen-v1-olmo.md), fixed before output.

Dispositions come unchanged from v1's score.decide; only the next actions differ, because the 7B is the second
checkpoint. Every action that would need further paid execution is a request to the owner, never an
authorisation: inherited repair and redesign rules grant no additional paid runs.
"""

from score import decide

ACTIONS = {
    "invalid": "reproduce_fault_then_request_owner_approval_for_one_repair_rerun_of_invalid_gates",
    "gate1_fail": "reassess_two_checkpoint_answer_channel_failure_before_any_model_proposal",
    "gate1_format_limited": "request_owner_approval_for_one_gate1_answer_format_redesign_on_fresh_material_on_7b",
    "gate2_fail": "request_owner_approval_for_one_report_wording_redesign_on_fresh_material_on_7b",
    "pass": "request_owner_approval_for_next_instrument_stage_on_7b",
}


def decide_olmo(g1, g2, g3, invalid):
    v1 = decide(g1, g2, g3, invalid)
    disp = v1["dispositions"]
    if disp["gate1"] == "invalid" or disp["gate2"] == "invalid":
        action = ACTIONS["invalid"]
    elif disp["gate1"] == "fail":
        action = ACTIONS["gate1_fail"]
    elif disp["gate1"] == "fail_format_limited":
        action = ACTIONS["gate1_format_limited"]
    elif disp["gate2"] == "fail":
        action = ACTIONS["gate2_fail"]
    else:
        action = ACTIONS["pass"]
    return {"computational_invalid_gates": v1["computational_invalid_gates"], "dispositions": disp,
            "next_action": action, "table": "capability-screen-v1-olmo"}
