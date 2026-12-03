"""Software checks for the sprint harness on a tiny random OLMo 3 model with the pinned 32B tokenizer and template.

No language-model evidence: the model is randomly initialised. Checks: the open-turn rendering keeps the passage at
the end; the prefix site is found unchanged in prefix, clue and question sequences; a sham edit changes nothing; a
replace edit at a layer changes later states and leaves earlier positions untouched (causality); probes and the
behavioural branch return finite values; one family runs end to end through the sweep into the ledger; the side test covers every condition; and the Phase 1
material (16 development families) runs through every readout calibration test and baseline.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/sprint/check_harness.py
"""

import json
from pathlib import Path
import sys
import tempfile

import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE)]
from harness import Harness, Ledger  # noqa: E402
import explore_histories as ex  # noqa: E402

TOKENIZER = Path("D:/ic-data/olmo31-32b-instruct-tokenizer")
PASSED = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    PASSED.append(name)


def tiny():
    from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
    config = AutoConfig.from_pretrained(TOKENIZER, local_files_only=True)
    config.update({"hidden_size": 64, "intermediate_size": 128, "num_hidden_layers": 8, "num_attention_heads": 4,
                   "num_key_value_heads": 4, "head_dim": 16})
    if getattr(config, "layer_types", None):
        config.layer_types = ["full_attention"] * 8
    torch.manual_seed(0)
    model = AutoModelForCausalLM.from_config(config, attn_implementation="eager").to(torch.float32)
    tok = AutoTokenizer.from_pretrained(TOKENIZER, local_files_only=True)
    return Harness(model, tok)


def main():
    h = tiny()
    family = json.loads((ROOT / "pilot/stimuli-v1.json").read_text(encoding="utf-8"))["development"][0]
    text = h.render(family["prefix"])
    check("open_turn_ends_with_the_passage", text.endswith(family["prefix"]) and "<|im_end|>" not in text.split("user")[-1])
    prefix = family["prefix"]
    donor = family["donors"][0][0] + " " + prefix
    for name, passage, question in (("prefix", prefix, None), ("clue", prefix + " " + family["clues"][0], None),
                                    ("donor", donor, None),
                                    ("question", prefix, "Which sense?\nA. x\nB. y\nAnswer with only A or B.")):
        text = h.render(passage, question)
        positions = h.site(passage, text, h.ids(text), prefix, 2)
        check(f"prefix_site_found_in_{name}", len(positions) == 2)
    passage = prefix + " " + family["clues"][0]
    text = h.render(passage)
    ids = h.ids(text)
    positions = h.site(passage, text, ids, prefix, 2)
    layers = [2, 3]
    every = {6: tuple(range(len(ids)))}
    base, _ = h.forward(ids, capture=every)
    sham, _ = h.forward(ids, edits=h.edits("sham", layers, prefix=prefix)(passage, text, ids), capture=every)
    check("sham_changes_nothing", torch.equal(base[6], sham[6]))
    values = {l: torch.randn(2, 64) * 10 for l in layers}
    edited, _ = h.forward(ids, edits=h.edits("replace", layers, values, prefix=prefix)(passage, text, ids), capture=every)
    first = positions[0]
    check("replace_leaves_earlier_positions", torch.allclose(base[6][:first], edited[6][:first], atol=1e-5))
    check("replace_changes_the_site_and_later_positions", not torch.allclose(base[6][first:], edited[6][first:], atol=1e-3))
    rows = h.site_states(family["prefix"], family["prefix"], [2])
    check("site_states_read_two_rows", rows[2].shape == (2, 64))
    protos = h.prototypes(family["anchors"], [4, 6])
    _, states = h.final_states(family["prefix"], [4, 6])
    score = h.probe(states[4], protos[4])["score"]
    check("probe_is_finite", score is not None and torch.isfinite(torch.tensor(score)))
    b = h.behaviour(family["prefix"], *family["questions"][0])
    check("behaviour_is_finite", all(map(lambda v: torch.isfinite(torch.tensor(v)), b["by_order"])) and 0 < b["label_mass"] <= 1)
    with tempfile.TemporaryDirectory() as tmp:
        ledger = Ledger(Path(tmp) / "ledger.jsonl")
        rows = ex.family_rows(h, family, ledger, ex.configs(8, "small"), 8)
        lines = (Path(tmp) / "ledger.jsonl").read_text(encoding="utf-8").splitlines()
        check("sweep_writes_every_arm", len(rows) == 10 and len(lines) == 10)
        table = ex.summarise(rows)
        check("summary_has_both_configurations", len(table) == 2 and all(len(t["pairs"]) == 2 for t in table))
        rows = ex.family_rows(h, family, Ledger(Path(tmp) / "neutral.jsonl"), ex.configs(8, "small")[:1], 8, neutral=True)
        check("neutral_reading_is_after_the_site", all(set(r["result"]) == {"pre", "post0", "post1", "preN"} for r in rows)
              and rows[0]["result"]["preN"]["probe"] != rows[0]["result"]["pre"]["probe"])
    early = ex.configs(64, "early")
    check("early_configurations_stay_in_the_first_three_eighths", len(early) == 28
          and max(l for c in early for l in c["layers"]) < 24 and min(l for c in early for l in c["layers"]) == 0)
    single = ex.configs(64, "single")
    check("single_layer_configurations", len(single) == 24 and all(len(c["layers"]) == 1 for c in single)
          and sorted({c["layers"][0] for c in single}) == [2, 6, 10, 14, 18, 22])
    import side_generated as sg
    side = sg.Side(h)
    with tempfile.TemporaryDirectory() as tmp:
        ledger = Ledger(Path(tmp) / "side.jsonl")
        sg.CLASS_MARGIN = -1e9  # a random model cannot class answers; force sense 0 to exercise every branch
        rows = side.family(family, ledger)
        r = [row["result"] for row in rows]
        check("side_test_gives_one_same_and_one_changed_history", sorted(x["truth"] for x in r) == ["changed", "same"])
        check("side_test_replay_is_identical", all(x["replay_identical"] for x in r))
        check("side_test_scores_every_condition", all(set(x) >= {"self", "authored", "observer"} for x in r)
              and all(len(x["self"]["by_rotation"]) == 3 for x in r))
        summary = sg.summarise(rows)
        check("side_test_summary", summary["used"] == 2 and summary["self"]["n_changed"] == 1)
    check("auroc_reference_values", sg.auroc([2.0, 1.0], [0.0]) == 1.0 and sg.auroc([0.0], [0.0]) == 0.5
          and sg.auroc([], [1.0]) is None)
    import calibrate_readouts as cr
    phase1 = json.loads((ROOT / "pilot/sprint/phase1-material-v1.json").read_text(encoding="utf-8"))["development_screen"]
    check("phase1_material_has_the_16_development_families", len(phase1) == 16
          and all(len(f["clues"]) == 2 and [len(g) for g in f["donors"]] == [2, 2] for f in phase1))
    cal = cr.Calibration(h, [2, 4, 6])
    probe, prefix = cal.probe_rows(phase1[0], phase1[1])
    kinds = [r["test"] for r in probe]
    check("calibration_runs_every_probe_test", kinds.count("anchor_cv") == 4 and kinds.count("clue") == 2
          and kinds.count("donor") == 4 and set(prefix) == {"2", "4", "6"})
    check("calibration_has_every_baseline", all({"probe", "mixed", "foreign", "bag"} <= set(r["scores"]) for r in probe
                                                if r["test"] != "anchor_cv")
          and all(r["scores"]["bag"] is not None for r in probe))
    beh = cal.behaviour_rows(phase1[0])
    check("calibration_asks_both_questions_of_every_passage", len(beh) == 20 and all(0 < r["label_mass"] <= 1 for r in beh))
    summary = cr.summarise([{"probe": probe, "behaviour": beh}])
    check("calibration_summary_counts", summary["probe_accuracy"]["clue|probe|4"]["n"] == 2
          and summary["behaviour_accuracy"]["donor|q1"]["n"] == 4)
    check("calibration_sign_rule_counts_zero_and_missing_as_wrong", cr.correct(1.0, 0) and cr.correct(-1.0, 1)
          and not cr.correct(None, 0) and not cr.correct(0.0, 1))
    print(json.dumps({"passed": len(PASSED), "checks": PASSED}, indent=1))


if __name__ == "__main__":
    main()
