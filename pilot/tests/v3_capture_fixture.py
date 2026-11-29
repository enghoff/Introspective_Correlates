"""Known activation oracle for the actual Reader block-input capture operation."""

from pathlib import Path
from types import SimpleNamespace
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import resources
resources.limit_threads()
import torch
from modeling import Reader


class AddBlock(torch.nn.Module):
    def __init__(self, value):
        super().__init__()
        self.value = value

    def forward(self, hidden):
        return hidden + self.value


class KnownBackbone(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = torch.nn.ModuleList(AddBlock(i+1) for i in range(24))

    def forward(self, input_ids, use_cache):
        assert use_cache is False
        positions = torch.arange(input_ids.shape[1]).reshape(1, -1)
        hidden = torch.stack((input_ids, positions), dim=-1).float()
        for layer in self.layers:
            hidden = layer(hidden)
        return SimpleNamespace(last_hidden_state=hidden)


def controls():
    reader = Reader.__new__(Reader)
    reader.device = torch.device('cpu')
    reader.model = SimpleNamespace(model=KnownBackbone())
    expected = torch.tensor([219., 212.])  # token 9 / position 2 + sum(1..20)
    for layer, position, matches in ((20, -1, True), (20, -2, False), (19, -1, False)):
        captured, _, _ = reader.forward([3, 7, 9], capture={layer: (position,)})
        assert torch.equal(captured[layer][0], expected) == matches
    assert not any(block._forward_pre_hooks for block in reader.model.model.layers)
    print('Actual capture oracle passes block20 terminal input; rejects shifted tensor position and layer; hooks removed.')


if __name__ == '__main__':
    controls()
