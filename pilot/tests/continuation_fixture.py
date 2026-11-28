"""Known-logit sentinels for the proposed label-free answer instrument."""

from pathlib import Path
from types import SimpleNamespace
import sys

PILOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PILOT), str(PILOT / "redesign")]

import resources

resources.limit_threads()
import torch
from continuations import score_answer_pair
from modeling import Reader


class FixtureReader(Reader):
    def __init__(self, position_shift=0):
        self.device = torch.device("cpu")
        self.position_shift = position_shift
        entries = {"prefix": [0, 1], "prefix first": [0, 1, 3, 7],
                   "prefix second": [0, 1, 5, 9], "prefix short": [0, 1, 3],
                   "prefix merged": [0, 8, 7]}
        self.tokenizer = SimpleNamespace(encode=lambda text, **kwargs: entries[text])
        logits = torch.zeros((1, 4, 10))
        logits[0, 1, 3], logits[0, 1, 5] = 2, -1
        logits[0, 2, 7], logits[0, 2, 9] = 3, 0
        self.model = SimpleNamespace(
            model=lambda **kwargs: SimpleNamespace(last_hidden_state=logits),
            lm_head=torch.nn.Identity(),
        )

    def forward(self, tokens, *, intervention=None, score_at=None):
        shift = self.position_shift
        positions = slice(score_at.start + shift, score_at.stop + shift)
        return super().forward(tokens, intervention=intervention, score_at=positions)


def rejects(answers):
    try:
        score_answer_pair(FixtureReader(), "prefix", answers)
    except ValueError:
        return True
    return False


def continuation_controls():
    answers = (" first", " second")
    result = score_answer_pair(FixtureReader(), "prefix", answers)
    assert abs(result["margin_nats"] - 6) < 1e-6
    assert abs(score_answer_pair(FixtureReader(), "prefix", answers[::-1])["margin_nats"] + 6) < 1e-6
    assert abs(score_answer_pair(FixtureReader(1), "prefix", answers)["margin_nats"]) < 1e-6
    assert rejects((" first", " short"))
    assert rejects((" first", " merged"))
    assert rejects((" first", " first"))


if __name__ == "__main__":
    continuation_controls()
    print("Label-free fixture recovered +6 and -6 nats and rejected invalid boundaries and targets.")
