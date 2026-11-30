"""Exercise actual hooks, branch isolation, centroid fit and reduction; no weights."""

from copy import deepcopy
import json
import math
from types import SimpleNamespace

import torch

from model_path import DegenerateFit, check_trace, fit, forward, reduce
from plan import render


class CausalMix(torch.nn.Module):
    def forward(self, hidden):
        return hidden.cumsum(dim=1).to(torch.bfloat16)


class FixtureModel(torch.nn.Module):
    """Known causal wiring fixture, never a semantic model result."""
    def __init__(self):
        super().__init__()
        self.layers = torch.nn.ModuleList([CausalMix() if i == 15 else torch.nn.Identity() for i in range(28)])
        self.model = SimpleNamespace(layers=self.layers)
        self.observed = []
        self.fail = False

    def forward(self, input_ids, use_cache):
        if use_cache is not False:
            raise ValueError("cache enabled")
        self.observed.append(input_ids.tolist())
        hidden = ((input_ids.remainder(8).float().unsqueeze(-1) + torch.arange(1536).remainder(8).float()/8)
                  .to(torch.bfloat16))
        for i,layer in enumerate(self.layers):
            hidden = layer(hidden)
            if self.fail and i == 16:
                raise ValueError("deliberate model exception")
        logits = torch.zeros(1,input_ids.shape[1],151936,dtype=torch.bfloat16)
        logits[:,:,0:2] = hidden[:,:,0:2]
        return SimpleNamespace(logits=logits)


def same(left,right,keys=None):
    return all(torch.equal(left[k],right[k]) for k in (left if keys is None else keys))


def main():
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    reader = SimpleNamespace(model=FixtureModel(),device=torch.device("cpu"))
    layout = {"input_ids":[10,20,29215],"boundary_index":2,"wrong_index":0,
              "branches":[{"input_ids":[10,20,29215,40],"score_index":3},
                          {"input_ids":[10,20,29215,50,60],"score_index":4}]}
    source = torch.full((1536,),2.,dtype=torch.bfloat16)
    preserved = source.clone()
    passed = []

    def check(name,condition):
        if not condition:
            raise AssertionError(name)
        passed.append(name)

    def reject(name,operation):
        try:
            operation()
        except (ValueError,KeyError,TypeError):
            passed.append(name)
        else:
            raise AssertionError(name+" accepted")

    prefix,trace = forward(reader,layout)
    check_trace(prefix,trace,layout,"clean")
    check("actual_wrong_site_before_retained_from_prefix",torch.equal(prefix["h14_wrong_before"],prefix["edit_before"]-5))
    fields = set(prefix)-{"projected_logits"}
    branches = [forward(reader,layout,suffix=s)[0] for s in (0,1)]
    check("actual_causal_branch_prefix_isolation", all(same(prefix,b,fields) for b in branches))
    check("only_declared_tokens_entered",reader.model.observed == [[[10,20,29215]],[[10,20,29215,40]],[[10,20,29215,50,60]]])
    for s in (0,1):
        sham,t = forward(reader,layout,"sham",prefix["h14_boundary_before"],s)
        check_trace(sham,t,layout,"sham",prefix["h14_boundary_before"])
        check("actual_sham_full_dictionary_exact_"+str(s),same(sham,branches[s]))
    for arm in ("main","mismatch","wrong"):
        observations = []
        for s in (0,1):
            raw,t = forward(reader,layout,arm,source,s)
            check_trace(raw,t,layout,arm,source)
            observations.append(raw)
            check("actual_single_copy_"+arm+str(s),torch.equal(raw["edit_after"],source)
                  and t["changed_positions"] == [0 if arm == "wrong" else 2])
        check("actual_patched_boundary_branch_isolation_"+arm,same(observations[0],observations[1],fields))
        check("actual_changed_state_reaches_diagnostic_"+arm,not torch.equal(observations[0]["projected_logits"],branches[0]["projected_logits"]))
    check("retained_source_not_mutated",torch.equal(source,preserved))
    check("actual_hooks_removed_after_success",not reader.model.layers[14]._forward_pre_hooks and not reader.model.layers[24]._forward_pre_hooks)
    reader.model.fail = True
    reject("deliberate_forward_exception",lambda:forward(reader,layout,"main",source,0))
    reader.model.fail = False
    check("actual_hooks_removed_after_exception",not reader.model.layers[14]._forward_pre_hooks and not reader.model.layers[24]._forward_pre_hooks)
    for layer in ("14","24"):
        bad = deepcopy(trace)
        bad["hook_calls"][layer] = True
        reject("boolean_hook_count_"+layer,lambda bad=bad:check_trace(prefix,bad,layout,"clean"))
    bad = deepcopy(trace)
    bad["boundary_index"] = True
    reject("boolean_boundary_trace",lambda:check_trace(prefix,bad,layout,"clean"))
    bad = deepcopy(trace)
    bad["changed_positions"] = [True]
    reject("boolean_changed_position",lambda:check_trace(prefix,bad,layout,"clean"))
    main_raw,main_trace = forward(reader,layout,"main",source,0)
    bad = deepcopy(main_trace)
    bad["changed_positions"] = []
    reject("false_unchanged_trace",lambda:check_trace(main_raw,bad,layout,"main",source))
    reject("rebound_different_source",lambda:check_trace(main_raw,main_trace,layout,"main",source+1))
    wrong_raw,wrong_trace = forward(reader,layout,"wrong",source,0)
    wrong_raw = deepcopy(wrong_raw)
    wrong_raw["h14_wrong_before"] += 1
    reject("wrong_site_before_must_match_retained_token",lambda:check_trace(wrong_raw,wrong_trace,layout,"wrong",source))
    reject("missing_source",lambda:forward(reader,layout,"main"))
    reject("source_precision_changed",lambda:forward(reader,layout,"main",source.float()))
    reject("nonfinite_source",lambda:forward(reader,layout,"main",source*float("nan")))
    reject("clean_receives_source",lambda:forward(reader,layout,"clean",source))
    reject("boolean_suffix",lambda:forward(reader,layout,suffix=True))
    bad_layout = deepcopy(layout)
    bad_layout["input_ids"][0] = True
    reject("boolean_input_token",lambda:forward(reader,bad_layout))
    bad_layout = deepcopy(layout)
    bad_layout["branches"][0]["input_ids"][0] = 99
    reject("diagnostic_rewrites_prefix",lambda:forward(reader,bad_layout,suffix=0))
    bad_layout = deepcopy(layout)
    bad_layout["branches"][0]["score_index"] = 2
    reject("wrong_target_projection_position",lambda:forward(reader,bad_layout,suffix=0))
    bad_layout = deepcopy(layout)
    bad_layout["boundary_index"] = 1
    reject("nonterminal_boundary",lambda:forward(reader,bad_layout))
    bad_layout = deepcopy(layout)
    bad_layout["wrong_index"] = 2
    reject("wrong_site_equals_boundary",lambda:forward(reader,bad_layout))
    ledger = render()
    fit_raw = {r["id"]:{"h24":torch.full((1536,),1. if r["class"] == 0 else -1.,dtype=torch.bfloat16)}
               for r in ledger["rows"] if r["partition"] == "fit"}
    fitted = fit(ledger,fit_raw)
    check("actual_host_only_centroid_fit",torch.equal(fitted["mu_first"],torch.ones(1536,dtype=torch.float64))
          and torch.equal(fitted["mu_second"],-torch.ones(1536,dtype=torch.float64)))
    check("actual_fit_replay_exact",same(fitted,fit(ledger,fit_raw)))
    bad_fit = deepcopy(fit_raw)
    bad_fit["calibration_leak"] = next(iter(bad_fit.values()))
    reject("fit_rejects_calibration_or_extra_source",lambda:fit(ledger,bad_fit))
    bad_fit = deepcopy(fit_raw)
    for r in bad_fit.values():
        r["h24"].zero_()
    reject("degenerate_fit_no_fallback",lambda:fit(ledger,bad_fit))
    raw = deepcopy(prefix)
    raw["projected_logits"].zero_()
    raw["projected_logits"][0] = 2.
    for label,value,expected in (("first",1.,1.),("second",-1.,-1.),("midpoint",0.,0.)):
        raw["h24"].fill_(value)
        reduced = reduce(raw,[0,1],fitted)
        check("actual_readout_"+label,reduced["r"] == expected)
    logz = math.log(151935+math.exp(2))
    check("actual_full_output_width_normalization",abs(reduced["red_logp"]-(2-logz)) < 1e-12
          and abs(reduced["blue_logp"]+logz) < 1e-12 and reduced["L"] == 2.)
    reject("boolean_target_id",lambda:reduce(raw,[True,0],fitted))
    reject("same_target_twice",lambda:reduce(raw,[0,0],fitted))
    bad_raw = deepcopy(raw)
    bad_raw["projected_logits"] = bad_raw["projected_logits"][:151665]
    reject("projection_truncated_to_tokenizer_length",lambda:reduce(bad_raw,[0,1],fitted))
    bad_raw = deepcopy(raw)
    bad_raw["projected_logits"][100] = float("nan")
    reject("nonfinite_projection",lambda:reduce(bad_raw,[0,1],fitted))
    bad_readout = deepcopy(fitted)
    bad_readout["m"][0] += .1
    reject("changed_readout_center",lambda:reduce(raw,[0,1],bad_readout))
    print(json.dumps({"status":"actual_path_software_fixtures_no_model_weights", "count":len(passed),"passed":passed},indent=2))


if __name__ == "__main__":
    main()
