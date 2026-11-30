"""Exercise the real hook/fit/reduce path on fixed software fixtures, no weights."""

from copy import deepcopy
import json
import math
from types import SimpleNamespace

import torch

from model_path import check_trace, fit, forward, reduce
from plan import render


class FixtureModel(torch.nn.Module):
    """Identity blocks expose exact hook wiring; not a transformer model study."""

    def __init__(self):
        super().__init__()
        self.layers = torch.nn.ModuleList([torch.nn.Identity() for _ in range(28)])
        self.model = SimpleNamespace(layers=self.layers)
        self.observed_inputs = []

    def forward(self, input_ids, use_cache):
        if use_cache is not False:
            raise ValueError("cache was enabled")
        self.observed_inputs.append(input_ids.tolist())
        hidden = (torch.arange(1536).remainder(8).float() / 8).repeat(1, input_ids.shape[1], 1).to(torch.bfloat16)
        for layer in self.layers:
            hidden = layer(hidden)
        logits = torch.zeros(1, input_ids.shape[1], 151936, dtype=torch.bfloat16)
        logits[0, -1, :6] = hidden[0, -1, :6]
        return SimpleNamespace(logits=logits)


def main():
    torch.set_num_threads(4)
    reader = SimpleNamespace(model=FixtureModel(), device=torch.device("cpu"))
    layout = {"input_ids": [10, 20, 879], "who_index": 2, "noun_spans": {"H": {"token_indices": [0]}}, "target_ids": [374, 525, 572, 1033, 702, 614]}
    directions = {"d_a": torch.ones(1536, dtype=torch.float64), "d_b": torch.ones(1536, dtype=torch.float64) * 2, "irrelevant": torch.ones(1536, dtype=torch.float64) * 3}
    passed = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        passed.append(name)

    def reject(name, operation):
        try:
            operation()
        except (ValueError, KeyError, TypeError):
            passed.append(name)
        else:
            raise AssertionError(name + " accepted")

    clean, clean_trace = forward(reader, layout, "clean")
    sham, sham_trace = forward(reader, layout, "sham")
    check_trace(clean, clean_trace, layout, "clean")
    check_trace(sham, sham_trace, layout, "sham")
    check("actual_sham_raw_exact", all(torch.equal(clean[key], sham[key]) for key in clean))
    check("no_target_or_metadata_inserted", reader.model.observed_inputs == [[[10, 20, 879]], [[10, 20, 879]]])
    for arm in ("a_plus", "a_minus", "b_plus", "b_minus", "irrelevant_plus", "irrelevant_minus", "wrong_plus", "wrong_minus"):
        raw, trace = forward(reader, layout, arm, directions)
        check_trace(raw, trace, layout, arm, directions)
        expected_position = 0 if arm.startswith("wrong_") else 2
        check("actual_site_and_arithmetic_" + arm, trace["changed_positions"] == [expected_position])
        check("actual_hook_removal_" + arm, not reader.model.layers[10]._forward_pre_hooks and not reader.model.layers[20]._forward_pre_hooks)
    for layer in ("10", "20"):
        bad = deepcopy(clean_trace)
        bad["hook_calls"][layer] = True
        reject("reject_boolean_hook_count_" + layer, lambda bad=bad: check_trace(clean, bad, layout, "clean"))
    bad = deepcopy(clean_trace)
    bad["edit_position"] = 1
    reject("reject_wrong_position", lambda: check_trace(clean, bad, layout, "clean"))
    bad = deepcopy(clean_trace)
    bad["changed_positions"] = [True]
    reject("reject_boolean_changed_position", lambda: check_trace(clean, bad, layout, "clean"))
    bad_layout = deepcopy(layout)
    bad_layout["who_index"] = 1
    reject("reject_nonterminal_observation", lambda: forward(reader, bad_layout, "clean"))
    bad_layout = deepcopy(layout)
    bad_layout["input_ids"][0] = True
    reject("reject_boolean_token", lambda: forward(reader, bad_layout, "clean"))
    reject("reject_edit_without_frozen_directions", lambda: forward(reader, layout, "a_plus"))

    ledger = render()
    tensors = {}
    for row in ledger["rows"]:
        if row["partition"] in ("edit_a", "edit_b", "readout_fit"):
            sign = 1 if row["external_controller"] == "H" else -1
            tensors[row["id"] + ":clean"] = {
                "h10_who_before": torch.full((1536,), sign * 0.5, dtype=torch.bfloat16),
                "h20": torch.full((1536,), sign, dtype=torch.bfloat16),
            }
    fitted = fit(ledger, tensors)
    check("actual_fit_disjoint_membership_means", torch.equal(fitted["d_a"], torch.ones(1536, dtype=torch.float64)) and torch.equal(fitted["d_b"], fitted["d_a"]))
    check("actual_random_control_norm", abs(float(torch.linalg.vector_norm(fitted["irrelevant"]) - torch.linalg.vector_norm(fitted["d_a"]))) < 1e-12)
    check("actual_fit_replay_exact", all(torch.equal(value, fit(ledger, tensors)[key]) for key, value in fitted.items()))
    raw = deepcopy(clean)
    raw["h20"] = fitted["centroid_h"].to(torch.bfloat16)
    raw["projected_logits"].zero_()
    raw["projected_logits"][525] = 2.0
    reduced = reduce(raw, layout, fitted)
    logz = math.log(151935 + math.exp(2))
    check("actual_full_vocabulary_normalization", abs(reduced["pairs"][0]["singular_logp"] + logz) < 1e-12 and abs(reduced["pairs"][0]["plural_logp"] - (2 - logz)) < 1e-12)
    check("actual_readout_at_positive_centroid", reduced["r"] == 1.0)
    raw["h20"] = fitted["centroid_l"].to(torch.bfloat16)
    check("actual_readout_at_negative_centroid", reduce(raw, layout, fitted)["r"] == -1.0)
    raw["h20"].zero_()
    check("actual_readout_at_midpoint", reduce(raw, layout, fitted)["r"] == 0.0)
    bad_raw = deepcopy(raw)
    bad_raw["projected_logits"][0] = float("nan")
    reject("reject_nonfinite_projection", lambda: reduce(bad_raw, layout, fitted))
    bad_layout = deepcopy(layout)
    bad_layout["target_ids"][0] = True
    reject("reject_boolean_target", lambda: reduce(raw, bad_layout, fitted))
    bad_raw = deepcopy(raw)
    bad_raw["projected_logits"] = bad_raw["projected_logits"][:151665]
    reject("reject_truncated_to_tokenizer_length", lambda: reduce(bad_raw, layout, fitted))
    bad_tensors = deepcopy(tensors)
    for entry in bad_tensors.values():
        entry["h20"].zero_()
    reject("reject_degenerate_readout", lambda: fit(ledger, bad_tensors))
    print(json.dumps({"status": "actual_path_software_fixtures_only_no_weights_or_model_outputs", "checks": len(passed), "passed": passed}, indent=2))


if __name__ == "__main__":
    main()
