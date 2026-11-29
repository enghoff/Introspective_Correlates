"""One-prefix reproduction of the native FP32 normalization control failure."""

from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys
import time

PILOT = Path(__file__).resolve().parents[1]
ROOT = PILOT.parent
sys.path[:0] = [str(PILOT), str(PILOT/'syntax')]


def main(model_dir, output):
    import resources
    resources.limit_threads()
    import torch
    from safetensors.torch import save_file
    from checkpoints import build_signature, make_reader
    from native_screen import load, plan, preflight
    from run import git, sha, write_json
    from transformers import AutoTokenizer
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(1729)
    output.mkdir(parents=True, exist_ok=False)
    guard = resources.start_guard()
    item = plan(load())[0]
    tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True)
    config = json.loads((model_dir/'config.json').read_text())
    layout = preflight(tokenizer, load(), config['vocab_size'])[item['id']]
    signature = build_signature(model_dir, 'qwen15')
    signature.update(reproduction_source_sha256=sha(Path(__file__)),
                     native_data_sha256=sha(PILOT/'syntax/native-data-draft.json'))
    manifest = dict(question='Why does the first native vector fail the frozen 1e-5-nat normalization check?',
                    stopping_rule='Exactly one forward on the already exposed first prefix; no semantic gate.',
                    utc=datetime.now(timezone.utc).isoformat(), commit=git('rev-parse', 'HEAD'),
                    status=git('status', '--porcelain'), signature=signature, item=item, layout=layout)
    write_json(output/'manifest.json', manifest)
    reader = make_reader(model_dir, 'qwen15')
    projected = []
    handle = reader.model.lm_head.register_forward_hook(
        lambda module, inputs, result: projected.append(result.detach().cpu().clone()))
    try:
        _, probabilities, _ = reader.forward(layout['tokens'], score_at=[layout['position']])
    finally:
        handle.remove()
    if len(projected) != 1:
        raise ValueError('Expected one observed vocabulary projection')
    vector = probabilities[0].cpu().contiguous()
    logits = projected[0][0].contiguous()
    save_file({'log_probs_fp32': vector, 'projected_logits_bf16': logits}, str(output/'raw.safetensors'))
    values = vector.tolist()
    maximum = max(values)
    stable = maximum+math.log(math.fsum(math.exp(v-maximum) for v in values))
    reproduced = torch.log_softmax(logits.float(), dim=-1)
    double_normalized = torch.log_softmax(logits.double(), dim=-1).float()
    corrected_normalization = float(torch.logsumexp(double_normalized.double(), dim=-1))
    result = dict(vocab_size=len(values), projection_dtype=str(logits.dtype), saved_dtype=str(vector.dtype),
        minimum_log_probability_nats=min(values), maximum_log_probability_nats=maximum,
        python_stable_log_normalization_nats=stable,
        torch_fp32_log_normalization_nats=float(torch.logsumexp(vector, dim=-1)),
        torch_fp64_log_normalization_nats=float(torch.logsumexp(vector.double(), dim=-1)),
        probability_sum_fp64=float(torch.exp(vector.double()).sum()),
        exact_fp32_recomputation=torch.equal(vector, reproduced),
        fp64_normalization_then_fp32_storage_residual_nats=corrected_normalization,
        maximum_difference_from_fp64_normalized_nats=float((vector-double_normalized).abs().max()),
        raw_sha256=sha(output/'raw.safetensors'), elapsed_seconds=time.monotonic()-guard.started,
        resources=guard.read())
    write_json(output/'summary.json', result)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
