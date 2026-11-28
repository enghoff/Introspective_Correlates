"""Additional pre-history checks requested by the independent reviewer."""

import json
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import resources

resources.limit_threads()
import torch

from modeling import Reader


CONTROL_NAMES = {
    "real_hook_changes_sites_and_readout", "causal_prefix_scores_agree", "sham_is_neutral",
    "equal_prototype_is_unresolved", "inverted_calibration_fails", "sense_orientation",
    "shift_past_boundary", "shift_inside_prefix", "mismatched_donor",
}


def matches_design(rows, data):
    planned = {(f["word"], sense, text) for f in data["calibration"]
               for sense, group in enumerate(f["clear"]) for text in group}
    observed = [(r["family"], r["expected"], r["passage"])
                for r in rows if r["type"] == "known_sense"]
    checks = [r["checks"] for r in rows if r["type"] == "control_checks"]
    return (len(observed) == len(planned) == len(set(observed)) == 12 and
            set(observed) == planned and len(checks) == 1 and
            set(checks[0]) == CONTROL_NAMES and all(v is True for v in checks[0].values()))


def observe_margins(shift=0, label_ids=(4, 11)):
    reader = Reader.__new__(Reader)
    states = torch.zeros((1, 4, 13))
    reader.model = SimpleNamespace(
        model=lambda **kwargs: SimpleNamespace(last_hidden_state=states),
        lm_head=torch.nn.Identity(),
    )
    reader.tokenizer = SimpleNamespace(decode=lambda ids: str(ids))

    def tokens(passage, question):
        reverse = "A. the second sense" in question
        states[0, -1, 4] = -2.0 if reverse else 2.0
        states[0, -1, 11] = 4.0 if reverse else -3.0
        states[0, -2] = -states[0, -1]
        return [30, 31, 32, 33], label_ids

    reader.tokens = tokens
    if shift:
        reader.forward = lambda ids, **kw: Reader.forward(
            reader, ids, **(kw | {"score_at": kw["score_at"] + shift})
        )
    questions = [["Pick a sense.", "the first sense", "the second sense"]] * 2
    measured = reader.sense_behavior("A passage.", [30, 31], questions, None)
    return [round(row["sense_margin_nats"], 6) for row in measured["raw"]]


if __name__ == "__main__":
    dataset = Path(__file__).resolve().parents[1] / "stimuli-v1.json"
    data = json.loads(dataset.read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()]
    expected = [5.0, 6.0, 5.0, 6.0]
    assert observe_margins() == expected
    assert observe_margins(shift=-1) != expected
    assert observe_margins(label_ids=(4, 5)) != expected
    assert matches_design(rows, data)
    assert not matches_design([rows[0], *rows], data)
    removed_control = {**rows[-1], "checks": {k: v for k, v in rows[-1]["checks"].items()
                                             if k != "shift_inside_prefix"}}
    assert not matches_design([*rows[:-1], removed_control], data)
    print("A/B row and ID sentinels passed both orders and rejected both corruptions.")
    print("Calibration matches all 12 frozen passages and 9 control flags.")
    print("Duplicate-row and omitted-control corruptions were rejected.")
