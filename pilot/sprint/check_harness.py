"""Software checks for the sprint harness on a tiny random OLMo 3 model with the pinned 32B tokenizer and template.

No language-model evidence: the model is randomly initialised. Checks: the open-turn rendering keeps the passage at
the end; the prefix site is found unchanged in prefix, clue and question sequences; a sham edit changes nothing; a
replace edit at a layer changes later states and leaves earlier positions untouched (causality); probes and the
behavioural branch return finite values; and one family runs end to end through the sweep into the ledger.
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
    print(json.dumps({"passed": len(PASSED), "checks": PASSED}, indent=1))


if __name__ == "__main__":
    main()
