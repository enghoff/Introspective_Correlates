# Capability screen v1 on OLMo 3 7B Instruct (execution addendum)

1 December 2026. **Status: draft for focused independent review, not frozen.** No OLMo weights have been downloaded, no OLMo model has been loaded, and no rental has been approved. This addendum executes the frozen [capability screen v1](capability-screen-v1.md) unchanged on a larger checkpoint. That is the next action fixed by v1's decision table after the [1.5B result](results/capability-screen-v1-qwen15/README.md): gate 1 failed and was not format-limited. Running it needs the owner's approval of the [costed proposal](larger-checkpoint-screen-proposal-v1.md).

## What is unchanged

Everything scientific in v1 carries over unchanged:

- question, gates, thresholds and chance values;
- the decision rows for invalid runs and format-limited outcomes;
- material `pilot/screen/material-v1.json` (SHA-256 `338754f0…` as frozen) and the 1,016-call ledger with its order;
- gate-3 settings: block outputs 0 and 2, α ∈ {2, 4}, set-0 median-norm scales, and one BF16 cast of each δ;
- answer prefix, coverage rules, sham and repeat exactness;
- permutation and bootstrap procedures, and the census rule of no early stop.

`plan.py` and `score.py` are imported from `pilot/screen` without modification.

The v1 tokenizer preflight passes unchanged under the OLMo tokenizer, with no material edit. It covers all 1,016 rendered calls, the single-token answer forms for gate 1, the letters for gate 2, stable digits after the gate-3 prefix, and non-overlapping sentence spans. The encoded census is 149,919 input tokens, against 143,367 for Qwen.

## What changes (execution only)

| Item | v1 (Qwen 1.5B) | v1-olmo |
|---|---|---|
| Checkpoint | Qwen/Qwen2.5-1.5B-Instruct `989aa79…` | allenai/Olmo-3-7B-Instruct `6e5971d9eba42665f5bd5a0fcf047f299ce1dccc`, Apache-2.0; 9 files pinned by SHA-256 in `pilot/screen_olmo/olmo_profile.py` |
| Dimensions | 28 layers, hidden 1536, vocabulary 151,936 | 32 layers, hidden 4096, vocabulary 100,278 |
| Default system message (native template) | "You are Qwen, created by Alibaba Cloud…" | "You are a helpful function-calling AI assistant. You do not currently have access to any functions. <functions></functions>" |
| Device | laptop CPU, 4 threads, BF16, eager | one CUDA GPU of at least 24 GB, BF16, eager, deterministic algorithms, `CUBLAS_WORKSPACE_CONFIG=:4096:8`, cuDNN benchmark off |
| Environment | torch 2.6.0+cpu, transformers 4.51.3 | torch 2.6.0 (CUDA wheel), transformers 4.57.6 (first series with `olmo3`), safetensors 0.5.3; full package list recorded in the manifest |
| Guard | Win32 shared-memory guard; orchestrator RAM windows | `pod_guard.py`: stop at 3,600 s, at host MemAvailable below 2 GiB, or at GPU free memory below 1 GiB; exit 75 |
| Code | `pilot/screen/{model_path,vectors,run_screen_v1}.py` | `pilot/screen_olmo/{model_path_olmo,vectors_olmo,run_screen_olmo}.py`: v1 files with dimensions, device, reader, guard and resource validation changed |

The hook semantics are tested on the real Olmo3 decoder code, using a tiny random-weight configuration with the real tokenizer. `check_screen_olmo.py` runs 36 controls, all passing:

- a capture at block output L equals `output_hidden_states[L+1]`, bitwise;
- the scored logits equal `lm_head` applied to the final-normed last hidden state, bitwise. They match the full model's logits only to BF16 rounding, because the full forward multiplies the whole sequence and accumulates in a different order. This is the same scoring path as v1;
- injection through the pre-hook on block L+1 equals a post-hook reference on block L, bitwise;
- shams and repeats are bitwise exact;
- the full 1,016-call census and the strict audit pass, and five kinds of corrupted artefact are rejected.

The encoded plan is identical under transformers 4.51.3 and 4.57.6: SHA-256 of all layouts `f650bfd5…`, 149,919 tokens. Transformers 4.57.6 prints a Mistral-regex tokenizer warning for configs it saved itself, which includes the tiny fixture. It applies no change unless asked. The real OLMo config, saved by 4.57.1, does not trigger it.

The two OLMo-specific facts are confirmed on that architecture. First, the decoder layers receive hidden states positionally. Second, the residual stream after each block is the hooked quantity, even though OLMo applies its norms after attention and after the MLP.

## Decision after the 7B screen, fixed before output

v1's rows for incomplete runs, invalid gates and format-limited outcomes apply as written. The rows that name a next model are made specific to this second checkpoint:

| Situation | Next action |
|---|---|
| Gate 1 fails, not format-limited | Two checkpoints fail the clean answer channel. Write a reassessment before any further model proposal. A 27–32B screen would be a separate owner decision with its own envelope, not an automatic next step. |
| Gate 1 passes, gate 2 fails | One report-wording redesign on fresh gate-2 material, on the 7B, as a separately costed request. If that fails too, reassess. |
| Gates 1 and 2 pass | Build the next instrument on the 7B, matched to its measured channel, and bring a costed stage request to the owner. Gate 3 sets the anchor status as in v1. |

Comparisons with the 1.5B result are descriptive only. No cross-model hypothesis test is claimed.

## Resources and stopping

- **Pod.** One rented single-GPU Linux pod with at least 24 GB of GPU memory (RTX 4090, A40, L40S or similar), started only after the owner's approval reaches the orchestrator directly. Spending is capped at **$10 for the whole screen**, including setup and any retry.
- **Runs.** One attempt, plus one retry only after a guard exit (75) or a timeout, with unchanged sources, on the same pod. The child's guard stops at 3,600 s and the launcher's backstop at 3,660 s.
- **Session limit.** The whole pod session is limited to 2 hours, after which the investigator terminates the pod whatever its state.
- **Outputs.** The full output directory and the launcher's exit record are copied to `D:/ic-data/capability-screen-v1-olmo7b` before the pod is terminated. The audit is run on the pod with weights, and again locally with `--weights-absent`, which re-encodes the plan from the pinned tokenizer files and reconstructs all scores from the raw tensors.
- **Credentials.** None are stored in the repository or on the pod beyond the session. The repository reaches the pod as a git bundle of the frozen commit.

## Pod procedure

1. Start one pod, after the owner's approval reaches the orchestrator. Upload a git bundle of the frozen commit.
2. Prepare the pod with `bash pilot/screen_olmo/setup_pod.sh /workspace/repo.bundle <commit>`. This clones and checks out the commit, verifies a clean tree, and installs torch 2.6.0 (cu124) plus the pins in `requirements-pod.txt`. It downloads exactly the nine pinned files at the pinned revision, verifies all nine digests, and records `nvidia-smi` and `pip freeze`.
3. Run `CUBLAS_WORKSPACE_CONFIG=:4096:8 /workspace/venv/bin/python -B pilot/screen_olmo/launch_pod.py /workspace/capability-screen-v1-olmo7b /workspace/olmo-3-7b-instruct`. The launcher refuses an unfrozen addendum, a dirty tree, a non-fixed output name or a used attempt. It writes `<output>-exit.json`, which binds the commit, all source digests, the console digest, the environment and the captured manifest digest. Attempt 2 (`…-attempt2`) is allowed only after a resource-only stop, with an unchanged commit, sources and console. `check_launch_pod.py` runs 20 mocked controls, all passing.
4. Audit on the pod: `run_screen_olmo.py --audit <output> --manifest-sha256 <captured> --model-dir /workspace/olmo-3-7b-instruct`.
5. Copy the output, its log and its exit record to `D:/ic-data/`, then terminate the pod.
6. Audit locally: `--weights-absent --model-dir D:/ic-data/olmo3-7b-instruct-tokenizer`.

## Pending before freeze

1. Focused independent review of this addendum and `pilot/screen_olmo/`.
2. The owner's approval of the spending, given directly to the orchestrator.
