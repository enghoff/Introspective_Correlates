"""Numerical and literal-input controls for the corrected native primitive."""

import math
from pathlib import Path
import sys
import types

PILOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PILOT), str(PILOT/'syntax')]


def controls():
    import resources
    resources.limit_threads()
    import torch
    from native64 import normalize_projection, project_prefix
    torch.set_num_threads(4)
    for values in ([0., 0., 0.], [1000., 1004., 1000.], [-1000., -900., -1000.]):
        logits = torch.tensor(values, dtype=torch.bfloat16)
        result = normalize_projection(logits)
        assert result.dtype == torch.float64
        assert abs(float(torch.logsumexp(result, dim=-1))) <= 1e-12
        assert torch.isfinite(result).all()
    for logits in (torch.tensor([], dtype=torch.bfloat16), torch.tensor([1.], dtype=torch.bfloat16),
                   torch.tensor([0., -torch.inf], dtype=torch.bfloat16), torch.tensor([0., 1.]), torch.tensor([[0., 1.]], dtype=torch.bfloat16),
                   torch.tensor([0., torch.nan], dtype=torch.bfloat16),
                   torch.tensor([0., torch.inf], dtype=torch.bfloat16)):
        try: normalize_projection(logits)
        except ValueError: pass
        else: raise AssertionError('Invalid projection accepted')
    calls = []
    class Trunk(torch.nn.Module):
        def forward(self, input_ids, use_cache):
            calls.append((input_ids.tolist(), use_cache))
            # Positions differ, so a wrong causal position cannot pass.
            values = torch.arange(input_ids.shape[1]*3).reshape(1, -1, 3).to(torch.bfloat16)
            return types.SimpleNamespace(last_hidden_state=values)
    head = torch.nn.Linear(3, 6, bias=False).to(dtype=torch.bfloat16)
    with torch.no_grad():
        head.weight.copy_(torch.arange(18, dtype=torch.bfloat16).reshape(6, 3)/16)
    reader = types.SimpleNamespace(device=torch.device('cpu'), model=types.SimpleNamespace(model=Trunk(), lm_head=head))
    projected = project_prefix(reader, [7, 8, 9])
    expected = head(torch.tensor([[6., 7., 8.]], dtype=torch.bfloat16))[0]
    assert torch.equal(projected, expected) and calls == [([[7, 8, 9]], False)]
    for tokens in ([], [True], [-1], [1.5]):
        try: project_prefix(reader, tokens)
        except ValueError: pass
        else: raise AssertionError('Invalid literal token IDs accepted')
    class InvalidHead(torch.nn.Module):
        def __init__(self, rank):
            super().__init__()
            self.rank = rank
        def forward(self, values):
            return values.unsqueeze(0) if self.rank else values.float()
    for rank in (False, True):
        reader.model.lm_head = InvalidHead(rank)
        try: project_prefix(reader, [7, 8, 9])
        except ValueError: pass
        else: raise AssertionError('Unexpected projected profile accepted')
    print('Native64: finite/profile guards, extreme-offset normalization, literal input, final-position and no-cache controls pass.')


def retained_fault_control(path):
    import torch
    from safetensors.torch import load_file
    from native64 import normalize_projection
    values = load_file(str(path))
    raw = values['log_probs_fp32']
    fixed = normalize_projection(values['projected_logits_bf16'])
    before = float(torch.logsumexp(raw.double(), dim=-1))
    after = float(torch.logsumexp(fixed, dim=-1))
    assert abs(before) > 1e-5 and abs(after) <= 1e-12
    maximum = float(fixed.max())
    stable = maximum+math.log(math.fsum(math.exp(float(v)-maximum) for v in fixed))
    assert abs(stable) <= 1e-12
    print(f'Retained normalization fault: {before:.12g} nats; FP64 profile residual {after:.12g} nats; Python independent residual {stable:.12g} nats.')


if __name__ == '__main__':
    controls()
    if len(sys.argv) == 2:
        retained_fault_control(Path(sys.argv[1]))
