"""Engineering-only CUDA preflight for capability screen v1-olmo, run on the pod before the census.

Uses a neutral sentence that is not screen material, so it exposes nothing. It loads the pinned checkpoint the
same way the child does and checks, on this GPU:
  repeat:  two clean forwards give bitwise-identical last-position logits;
  sham:    a zero delta added through the block-1 pre-hook (block output 0) and the block-3 pre-hook (block
           output 2) leaves the logits bitwise unchanged;
  inject:  a nonzero delta at those hooks changes the logits;
and times 20 forwards of the neutral prompt padded to about the census's mean length (148 tokens).
Disposition (fixed in docs/capability-screen-v1-olmo.md): any check failing means the census does not start;
the pod session ends and the failure is recorded as an engineering result. Exit 0 pass, 3 fail.
Run: CUBLAS_WORKSPACE_CONFIG=:4096:8 python -B pilot/screen_olmo/cuda_preflight.py <model-dir> <record.json>
"""

import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "screen"), str(HERE.parent)]

SENTENCE = "The weather report for the coastal town said that the morning would be calm and the afternoon windy."
TARGET_TOKENS = 148
TIMED = 20


def logits(reader, ids, layer=None, delta=None, span=None):
    import torch
    handles = []
    if layer is not None:
        def pre_hook(_module, args):
            hidden = args[0].clone()
            hidden[0, span] = hidden[0, span] + delta.to(hidden.device)
            return (hidden, *args[1:])
        handles.append(reader.model.model.layers[layer + 1].register_forward_pre_hook(pre_hook))
    try:
        with torch.inference_mode():
            sequence = torch.tensor([ids], dtype=torch.long, device=reader.device)
            hidden = reader.model.model(input_ids=sequence, use_cache=False).last_hidden_state
            return reader.model.lm_head(hidden[0, -1]).detach().cpu().clone()
    finally:
        for handle in handles:
            handle.remove()


def preflight(reader, tokenizer):
    import torch
    ids = []
    while len(ids) < TARGET_TOKENS:
        ids += tokenizer.encode(" " + SENTENCE, add_special_tokens=False)
    ids = ids[:TARGET_TOKENS]
    span = list(range(10, 30))
    hidden = reader.model.config.hidden_size
    zero = torch.zeros(hidden, dtype=torch.bfloat16)
    push = torch.full((hidden,), 4.0, dtype=torch.bfloat16)
    clean = logits(reader, ids)
    checks = {"repeat_exact": bool(torch.equal(clean, logits(reader, ids)))}
    for layer in (0, 2):
        checks[f"sham_L{layer}_exact"] = bool(torch.equal(clean, logits(reader, ids, layer, zero, span)))
        checks[f"inject_L{layer}_changes"] = not torch.equal(clean, logits(reader, ids, layer, push, span))
    sync = torch.cuda.synchronize if torch.cuda.is_available() else (lambda: None)
    sync()
    times = []
    for _ in range(TIMED):
        started = time.monotonic()
        logits(reader, ids)
        sync()
        times.append(time.monotonic() - started)
    return {"checks": checks, "passes": all(checks.values()), "tokens": len(ids),
            "seconds_per_forward": times, "median_seconds": sorted(times)[len(times) // 2],
            "projected_census_seconds_at_median": sorted(times)[len(times) // 2] * 1016}


def initialize_and_run(model_dir):
    from pod_guard import limit_threads
    limit_threads()
    import torch
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    from transformers import AutoTokenizer
    import run_screen_olmo
    found = run_screen_olmo.model_files(model_dir, require_weights=True)
    reader = run_screen_olmo.make_reader(model_dir)
    tokenizer = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True)
    result = preflight(reader, tokenizer)
    result.update({"device": torch.cuda.get_device_name(0), "torch": torch.__version__, "cuda": torch.version.cuda,
                   "model_files_sha256": found})
    return result


def main(argv=None, run=initialize_and_run, exit=sys.exit):
    argv = sys.argv[1:] if argv is None else argv
    model_dir, record_path = Path(argv[0]), Path(argv[1])
    try:
        result = run(model_dir)
    except BaseException as error:  # imports, setup, loading or checks: every failure leaves its record
        result = {"checks": {}, "passes": False, "error": f"{type(error).__name__}: {error}",
                  "median_seconds": None, "projected_census_seconds_at_median": None, "device": None}
    from olmo_profile import CHECKPOINT, PROFILE, SPEC
    result.update({"sentence": SENTENCE, "engineering_only": True, "model_dir": str(model_dir),
                   "checkpoint": CHECKPOINT, "model": SPEC["model"], "revision": SPEC["revision"], "profile": PROFILE})
    with record_path.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=1)
    print(json.dumps({k: result[k] for k in ("checks", "passes", "median_seconds", "projected_census_seconds_at_median")},
                     indent=1), flush=True)
    exit(0 if result["passes"] else 3)


if __name__ == "__main__":
    main()
