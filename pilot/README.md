# P4 pilot runner

Run from the repository root with Python 3.12 and the versions below. See the [frozen protocol](../docs/pilot-protocol-v1.md) for controls and interpretation.

## MEDIA execution

**29 November local-session update:** the owner instructed work locally on this system for now. The v3 qualification used `D:/ic-data/venv` and pinned weights under `D:/ic-data/qwen-0.5b-instruct`, with the native Windows guard. This supersedes WSL-only execution for this session; the arrangement below remains historical and applies when returning to MEDIA. See the [frozen v3 protocol](../docs/p4-instrument-v3.md), [local result](../docs/results/p4-v3/README.md) and [model-free artifact auditor](tests/audit_v3_calibration.py). V3 failed; do not rerun or tune its scored material.

The owner's 28 November 2026 instruction puts every model load and substantial CPU or GPU job in the shared `perception` WSL distro. Use `ssh -p 2222 percept@perception` and start granted jobs detached with `setsid nohup`. Use `/data/ic/repo` for the private origin checkout, `/data/ic/venv` for the environment, `/data/ic/cache` for weights and `HF_HOME`, and `/data/ic/logs` for transcripts. Set `OMP_NUM_THREADS`, `MKL_NUM_THREADS` and `OPENBLAS_NUM_THREADS` to `4`. Each run requires a written grant in the MEDIA bridge, including setup, dependency installation and weight downloads. Windows is the editing, Git and brief model-free test environment.

The CPU bootstrap is complete. The WSL checkout was cloned at `de01908` from the verified `/mnt/e/ic-data/ic-origin-main-de01908.bundle`, SHA-256 `ce899c31d753db04032e75462e62b71d5b017783111df130f68e74514ce52d89`. The virtual environment uses CPython `3.12.3` and was set up with `uv 0.13.5`. Verified pins are `torch==2.6.0+cpu`, `transformers==4.51.3`, `huggingface-hub==0.30.2`, `tokenizers==0.21.1` and `safetensors==0.5.3`. The dependency consistency check passed for 24 packages. The job finished in 31 seconds and peaked at 0.856 GiB of cgroup memory against the 1 GiB cap.

The successful log, script and exit status are under `/data/ic/logs` with prefix `wsl-bootstrap-bundle-20261128`. The script SHA-256 is `b6736c4d0ef0ca13b0483faaf4bf3c18da9ea5b0de8460a6eb949e552c9a822f`. The earlier `wsl-bootstrap-20261128` log records the direct GitHub clone failure. Future refreshes can fetch `main` with `git fetch /mnt/z/introspective-correlates main` and fast-forward to `FETCH_HEAD` from the clean WSL checkout. Qualify the Linux resource guard and record the granted execution profile before the first model batch.

## Historical Windows executions

The completed Windows runs used `E:/ic-data/venv`. CPU setup used `uv venv E:/ic-data/venv --python 3.12`, with `UV_CACHE_DIR`, `TEMP` and `TMP` under `E:/ic-data`. The pinned dependencies were `torch==2.6.0` from `https://download.pytorch.org/whl/cpu` and `transformers==4.51.3 huggingface-hub==0.30.2 tokenizers==0.21.1 safetensors==0.5.3`. Each run manifest records the complete versions, including transitive dependencies.

The Windows snapshot of [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) at revision `7ae557604adf67be50417f59c2c2f167def9a775` was stored at `E:/ic-data/qwen-0.5b-instruct`. It used the public files `config.json`, `tokenizer.json`, `tokenizer_config.json`, `model.safetensors`, and `LICENSE`. The model is Apache-2.0 and the weights are 988,097,824 bytes. The files came from unauthenticated requests. The runner checks the pinned safetensors digest and uses the local files offline.

```powershell
$pilotPython = 'E:/ic-data/venv/Scripts/python.exe'
& $pilotPython pilot/run.py controls --model-dir E:/ic-data/qwen-0.5b-instruct --output E:/ic-data/p4-v1-calibration
& $pilotPython pilot/analyze.py E:/ic-data/p4-v1-calibration/events.jsonl
```

The completed CUDA history batch ran the eight pairs after device-specific calibration and independent review.

```powershell
& $pilotPython pilot/run.py histories --model-dir E:/ic-data/qwen-0.5b-instruct --calibration E:/ic-data/p4-v1-calibration --output E:/ic-data/p4-v1-histories
& $pilotPython pilot/analyze.py E:/ic-data/p4-v1-histories/events.jsonl
```

Each command requires a new output directory. It saves a manifest, raw per-branch output in JSON Lines, and a summary. The Windows guard checks free memory and runner memory every 200 ms and bounds each command to 14 minutes. A limit stop exits with code 75. Each complete row is appended as it finishes. Keep any partial output and document the stop before arranging an authorized retry. A history command requires a completed passing calibration with the same code, data, protocol, model and environment fingerprints. Its manifest records the calibration output hash.

### Continue after a memory stop

In the revised runner, each pair is written by atomic replacement of the ledger. Following a memory stop, repeat the identical history command with `--resume` and the same output directory. The runner requires the same code, dataset, model, device and calibration digest, and resumes only the unfinished suffix of the pair order. A pair interrupted during its computation restarts. A completed pair is retained without rescoring. Record the stop and recovery in the study results. A successful run has a final event hash in its manifest.

The original partial CPU batch predates this ledger procedure and stays a separate artifact. The [CUDA execution profile](../docs/pilot-protocol-v1.md#cuda-execution-profile) uses the same commands with `--device cuda` in the CUDA virtual environment and requires device-specific calibration and fresh GPU lock and memory checks.

### Historical P4 v2 readout qualification

The [frozen v2 qualification](../docs/p4-instrument-v2.md) covers three new calibration families and no manipulated histories. The runner validates all token boundaries with the pinned tokenizer before loading weights. The default profile uses CPU BF16 with FP32 log probabilities and the Windows memory guard. A CUDA FP16 run requires a separate directory, independent calibration and the current shared GPU prechecks.

```powershell
$pilotPython = 'E:/ic-data/venv/Scripts/python.exe'
& $pilotPython pilot/redesign/qualify.py --preflight --model-dir E:/ic-data/qwen-0.5b-instruct
& $pilotPython pilot/redesign/qualify.py --model-dir E:/ic-data/qwen-0.5b-instruct --output E:/ic-data/p4-v2-cpu-calibration
& $pilotPython pilot/tests/audit_v2_calibration.py E:/ic-data/p4-v2-cpu-calibration
```

For an interrupted, matching run with a manifest, add `--resume` to the identical run command. The runner checks the plan, source and model hashes and continues the remaining ledger. A row includes both full semantic candidates and their positions, the no-question probe, the neutral comparison and the A/B diagnostic when applicable.

The audit verifies the frozen protocol and dataset fingerprints, checks the event hash and rebuilds the two gate readouts and null checks from saved scores. Its exit status indicates artifact consistency. The printed `passed` field is the calibration decision.
