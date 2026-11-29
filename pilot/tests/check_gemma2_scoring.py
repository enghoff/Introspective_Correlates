"""Eight-forward random tiny-config numerical diagnostic, not pretrained QA."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT/'pilot'
sys.path.insert(0, str(PILOT))


def sha(path):
    with path.open('rb') as stream: return hashlib.file_digest(stream, 'sha256').hexdigest()


def main(output):
    import resources
    resources.limit_threads()
    guard = resources.start_guard()
    import torch
    import transformers
    from safetensors.torch import save_file
    from transformers.models.gemma2.configuration_gemma2 import Gemma2Config
    from transformers.models.gemma2.modeling_gemma2 import Gemma2ForCausalLM
    import inspect
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    status = subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True).strip()
    if status: raise ValueError('Commit the diagnostic/protocol before numerical inference')
    output.mkdir(parents=True, exist_ok=False)
    protocol = ROOT/'docs/gemma2-scoring-diagnostic-v1.md'
    sources = [Path(__file__), PILOT/'resources.py', protocol,
        Path(inspect.getfile(Gemma2Config)), Path(inspect.getfile(Gemma2ForCausalLM))]
    source_hashes = {str(path): sha(path) for path in sources}
    manifest = dict(state='running', utc=datetime.now(timezone.utc).isoformat(),
        commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        question='Canonical vs direct-head/corrected-transform tiny Gemma2 arithmetic',
        pretrained_weights=False, actual_checkpoint=None, seed=1729, threads=4,
        python=sys.version, torch=torch.__version__, transformers=transformers.__version__,
        device='cpu', attention='eager', source_sha256=source_hashes,
        input_ids=[1, 5, 7, 9], planned_forwards=8)
    def write(name, value):
        (output/name).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    write('manifest.json', manifest)
    for index, path in enumerate(sources):
        shutil.copyfile(path, output/f'source-{index}-{path.name}')
        if sha(output/f'source-{index}-{path.name}') != source_hashes[str(path)]:
            raise ValueError('Diagnostic source changed during capture')
    rows = []
    for dtype_name, dtype in [('float32', torch.float32), ('bfloat16', torch.bfloat16)]:
        for cap in (None, 0.25):
            if time.monotonic()-guard.started >= 30: raise TimeoutError('Diagnostic time boundary')
            torch.manual_seed(1729)
            config = Gemma2Config(vocab_size=32, hidden_size=16, intermediate_size=32,
                num_hidden_layers=2, num_attention_heads=2, num_key_value_heads=1,
                head_dim=8, max_position_embeddings=32, sliding_window=8,
                final_logit_softcapping=cap, attention_dropout=0.0,
                pad_token_id=0, bos_token_id=1, eos_token_id=2)
            config._attn_implementation = 'eager'
            model = Gemma2ForCausalLM(config).to(dtype=dtype).eval()
            tokens = torch.tensor([[1, 5, 7, 9]], dtype=torch.long)
            with torch.inference_mode():
                canonical = model(input_ids=tokens, use_cache=False, logits_to_keep=1).logits[0, -1].cpu().contiguous()
                hidden = model.model(input_ids=tokens, use_cache=False).last_hidden_state
                projected = model.lm_head(hidden[0, [-1]])[0].cpu().contiguous()
                previous = model.lm_head(hidden[0, [-2]])[0].cpu().contiguous()
            if any(tuple(t.shape) != (32,) or t.dtype != dtype or not torch.isfinite(t).all()
                   for t in (canonical, projected, previous)):
                raise ValueError('Unexpected diagnostic projection profile')
            key = dtype_name+('_uncapped' if cap is None else '_stress_cap')
            raw_file = output/(key+'-raw.safetensors')
            save_file(dict(canonical=canonical, projected=projected, previous=previous), str(raw_file))
            # Raw mismatch is retained before prospective transform/validation.
            direct_difference = float((canonical.double()-projected.double()).abs().max())
            corrected = projected if cap is None else torch.tanh(projected/cap)*cap
            wrong_position = previous if cap is None else torch.tanh(previous/cap)*cap
            normalized = torch.log_softmax(corrected.double(), dim=-1)
            normalization = float(torch.logsumexp(normalized, dim=-1))
            corrected_file = output/(key+'-corrected.safetensors')
            save_file(dict(corrected=corrected, log_probs=normalized), str(corrected_file))
            checks = dict(direct_expected=(direct_difference == 0 if cap is None else direct_difference > 0),
                corrected_exact=torch.equal(corrected, canonical),
                wrong_position_differs=not torch.equal(wrong_position, canonical),
                normalized=abs(normalization) <= 1e-12)
            row = dict(profile=key, cap=cap, dtype=dtype_name, config=config.to_dict(),
                direct_maximum_difference_logit_units=direct_difference,
                corrected_maximum_difference_logit_units=float((canonical.double()-corrected.double()).abs().max()),
                normalization_residual_nats=normalization, checks=checks,
                raw=dict(path=raw_file.name, sha256=sha(raw_file)),
                corrected=dict(path=corrected_file.name, sha256=sha(corrected_file)))
            rows.append(row)
            write('partial-results.json', rows)
            print(key, json.dumps(checks), flush=True)
            del model
    result = dict(passed=all(all(row['checks'].values()) for row in rows),
        configurations=4, forwards=8, rows=rows, natural_model_qualification=False)
    write('summary.json', result)
    manifest.update(state='complete', summary_sha256=sha(output/'summary.json'),
        elapsed_seconds=time.monotonic()-guard.started, resources=guard.read())
    write('manifest.json', manifest)
    print(json.dumps(dict(passed=result['passed'], forwards=8, configurations=4,
        original_manifest_sha256=sha(output/'manifest.json'), natural_model_qualification=False), indent=2))


if __name__ == '__main__': main(Path(sys.argv[1]))
