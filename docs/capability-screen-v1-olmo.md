# Capability screen v1 on OLMo 3 7B Instruct (execution addendum)

1 December 2026. **Status: frozen before neural inference.** Revision 4, after [three review passes](reviews/capability-screen-v1-olmo.md). No OLMo weights have been downloaded and no OLMo model has been loaded. The owner has approved the [costed proposal](larger-checkpoint-screen-proposal-v1.md) ($10 cap); the rental itself waits for this addendum's freeze and for the owner's word to the orchestrator.

This addendum executes the frozen [capability screen v1](capability-screen-v1.md) unchanged on a larger checkpoint. That is the next action fixed by v1's decision table after the [1.5B result](results/capability-screen-v1-qwen15/README.md): gate 1 failed and was not format-limited.

## What is unchanged

Everything scientific in v1 carries over unchanged:

- question, gates, thresholds and chance values;
- material `pilot/screen/material-v1.json` and the 1,016-call ledger with its order;
- gate-3 settings: block outputs 0 and 2, α ∈ {2, 4}, set-0 median-norm scales, and one BF16 cast of each δ;
- answer prefix, coverage rules, sham and repeat exactness;
- permutation and bootstrap procedures, and the census rule of no early stop.

`plan.py` and `score.py` are imported from `pilot/screen` without modification. Gate dispositions come from v1's `score.decide` unchanged; only the next-action mapping is new (see the decision table below).

The material's identity is its committed blob, which has been unchanged since the v1 freeze `23e153c`. Its SHA-256 is `5987f400…` as LF bytes, which is how the Linux pod checks it out. The v1 freeze recorded `338754f0…`, the same content as CRLF bytes in the laptop's Windows checkout.

The v1 tokenizer preflight passes unchanged under the OLMo tokenizer, with no material edit. It covers:

- all 1,016 rendered calls;
- the single-token answer forms for gate 1;
- the letters for gate 2;
- stable digits after the gate-3 prefix;
- non-overlapping sentence spans.

The encoded census is 149,919 input tokens, against 143,367 for Qwen. The encoded layouts are identical under transformers 4.51.3 and 4.57.6 (SHA-256 `f650bfd5…`). Transformers 4.57.6 prints a Mistral-regex tokenizer warning only for configs that it saved itself, such as the tiny fixture, and changes nothing unless asked. The real OLMo config was saved by 4.57.1 and does not trigger the warning.

The gate-3 recipe (blocks 0 and 2, the set-0 median-norm scale) transfers as a fixed operational recipe. It does not establish equivalent functional depth or an equivalent perturbation effect across architectures. Because the anchor is exploratory and a miss cannot by itself change the checkpoint, that limitation is acceptable. The result depends on OLMo's native template, whose default system message mentions function calling while stating that none are available. The v1 material is screen-only. It has been exposed only through the 1.5B's outputs, and it stays excluded from any later calibration or confirmation.

## What changes (execution only)

| Item | v1 (Qwen 1.5B) | v1-olmo |
|---|---|---|
| Checkpoint | Qwen/Qwen2.5-1.5B-Instruct `989aa79…` | allenai/Olmo-3-7B-Instruct `6e5971d9eba42665f5bd5a0fcf047f299ce1dccc`, Apache-2.0. 10 files are pinned by SHA-256 in `olmo_profile.py`: 6 tokenizer and config files, the shard index, and 3 shards. The index must reference exactly the pinned shards. |
| Dimensions | 28 layers, hidden 1536, vocabulary 151,936 | 32 layers, hidden 4096, vocabulary 100,278 |
| Default system message | "You are Qwen, created by Alibaba Cloud…" | "You are a helpful function-calling AI assistant. You do not currently have access to any functions. <functions></functions>" |
| Device | laptop CPU, 4 threads, BF16, eager | One CUDA GPU of at least 24 GB, BF16, eager. Deterministic algorithms, `CUBLAS_WORKSPACE_CONFIG=:4096:8`, cuDNN benchmark off. CPU reductions pinned to 4 threads, as in v1, during both execution and audit. |
| Environment | torch 2.6.0+cpu, transformers 4.51.3 | torch 2.6.0 (cu124), transformers 4.57.6 (first series with `olmo3`), with the other pins in `requirements-pod.txt`. The full package list is recorded in the manifest and in the exit record. |
| Guard | Win32 shared-memory guard; orchestrator RAM windows | `pod_guard.py`. A measured breach (3,600 s, host MemAvailable below 2 GiB, or GPU free below 1 GiB) writes `resource-stop.json` and exits 75. A failure to measure writes `guard-fault.json` and exits 70. The record destination and handler exist before the first measurement (`run_screen_olmo.guarded`). The initial check, preflight and hashing, per-call checks and the background watcher therefore all classify identically. |
| Decision mapping | `score.decide` | `decide_olmo.py`: v1 dispositions with the 7B next actions below |
| Code | `pilot/screen/{model_path,vectors,run_screen_v1}.py` | `pilot/screen_olmo/{model_path_olmo,vectors_olmo,run_screen_olmo}.py`: the v1 files with dimensions, device, reader, threads, guard handling, resource validation, decision mapping and the audit modes changed |

Hook semantics were checked on the real Olmo3 decoder code, using a tiny random-weight configuration with the real tokenizer. Each block computes `u = h + norm(attn(h))`, then `h_next = u + norm(mlp(u))`, and passes `h_next` positionally into the next block. So the pre-hook on block L+1 captures and edits exactly block output L, and the final norm precedes `lm_head`. `check_screen_olmo.py` runs 96 controls, all passing:

- **Hooks:** a capture at block output L equals `output_hidden_states[L+1]` bitwise. The scored logits equal `lm_head` of the final-normed last hidden state bitwise, and match the full forward only to BF16 rounding, as in v1's scoring path. Pre-hook injection equals a post-hook reference bitwise. Shams and repeats are exact on CPU.
- **Census:** the full 1,016-call census and the strict audit pass, and five kinds of corrupted artefact are rejected.
- **Sharded loading:** a sharded checkpoint loads identically with its index and fails without it. The pinned index references exactly the three pinned shards.
- **Decisions:** every row of the 7B decision mapping is tested.
- **Guard:** resource limits and measurement faults are classified identically on both detection paths, including a breach on the first measurement and one during preflight.
- **Off-pod audit:** the field-confined tolerance and the replay of retained vectors and scales are tested. The fixture passes the off-pod audit. A CRLF checkout is rejected as non-canonical, and an LF clone is accepted.
- **CUDA preflight:** its logic is tested on the CPU fixture.

These controls do not establish CUDA behaviour. The engineering-only CUDA preflight below does that on the pod, before any screen material is used.

## Decision after the 7B screen, fixed before output

Which code enforces which row: `decide_olmo.py` produces the post-run rows (invalid, the gate-1 and gate-2 outcomes, pass). The launcher and adjudicator enforce the CUDA-preflight and incompletion rows. Failure after a redesign belongs to a later, separately approved protocol, which must enforce its own allowance.

| Situation | Next action (`decide_olmo` value) |
|---|---|
| **CUDA preflight fails:** repeat or sham not bitwise exact on the GPU, an injection with no effect, or any error | The launcher refuses to start the census without a passing preflight record, and binds that record's digest. Record an engineering result, end the pod session and reassess the execution route. No screen material is exposed. |
| **Run incomplete** (guard 75, backstop, crash, guard fault 70) | Preserve the output without interpreting it. Attempt 2 runs only after a resource-only stop (guard 75 with a recorded resource cause, or the backstop), and only if it fits the session (see below). Any other incompletion needs diagnosis and a focused review. An incomplete attempt 2 means reassess. |
| **Gate 1 or 2 computationally invalid** | `reproduce_fault_then_request_owner_approval_for_one_repair_rerun_of_invalid_gates`. Any rerun is a new paid request. A repeat invalidity closes the screen for reassessment. |
| **Gate 1 fails, not format-limited** | `reassess_two_checkpoint_answer_channel_failure_before_any_model_proposal`. A 27–32B screen would be a separate owner decision with its own envelope, never an automatic next step. |
| **Gate 1 fails, format-limited** | `request_owner_approval_for_one_gate1_answer_format_redesign_on_fresh_material_on_7b`. If the redesign also fails, reassess. |
| **Gate 1 passes, gate 2 fails** | `request_owner_approval_for_one_report_wording_redesign_on_fresh_material_on_7b`. If the redesign also fails, reassess. |
| **Gates 1 and 2 pass** | `request_owner_approval_for_next_instrument_stage_on_7b`, matched to the measured channel. Gate 3 sets the anchor status as in v1. |

No row grants further paid execution: every follow-up is a request to the owner. No threshold changes after output, and no gate is rerun to rescue a scientific failure. Comparisons with the 1.5B result are descriptive only. No cross-model test is claimed, and neither exposure nor a cross-model difference isolates model size as a cause.

## Resources and stopping

- **Pod.** One rented single-GPU Linux pod with at least 24 GB (RTX 4090, A40 or L40S) on RunPod Secure Cloud. The orchestrator holds the pod after the owner's approval reaches it directly. It enforces the **$10 ceiling** and a **2-hour fuse** on the pod, and ends the pod at the investigator's "done" or at the fuse. The fuse's UTC time is given to the launcher.
- **Session budget.** The launcher keeps 900 s before the fuse for audit and copy-back. Immediately before spawning, after recording the environment, it starts an attempt only if at least 1,800 s remain after that reserve. The attempt's backstop is the smaller of 3,660 s and the remaining time. Two maximal attempts cannot fit in one session, so attempt 2 runs only when it fits. Otherwise the incomplete attempt 1 is preserved as the result.
- **Price.** The actual hourly price, the card and any ancillary charges are recorded from the orchestrator's notices in the result record.
- **Outputs.** All attempt directories, consoles, exit records and the CUDA-preflight record are copied to `D:/ic-data/` before the pod ends, including incomplete attempts.
- **Credentials.** None are stored. The repository reaches the pod as a git bundle of the frozen commit. Access is by ssh with the laptop's existing key, through the orchestrator.

## Pod procedure

1. Prepare the pod: `bash pilot/screen_olmo/setup_pod.sh /workspace/repo.bundle <commit>`. This:
   - clones the bundle and checks out the commit (LF bytes), and verifies a clean tree;
   - installs torch 2.6.0 (cu124) and the pins in `requirements-pod.txt`;
   - downloads exactly the 10 pinned files at the pinned revision and verifies every digest and the shard index;
   - records `nvidia-smi` and `pip freeze`.
2. Run the CUDA preflight (engineering only): `cuda_preflight.py /workspace/olmo-3-7b-instruct /workspace/olmo7b-cuda-preflight.json`. The record is named outside the attempt prefix, so the sibling inventory stays exact. It uses a neutral sentence that is not screen material. It checks bitwise repeat equality, zero-delta sham equality at block outputs 0 and 2, and that an injection changes the logits. It times 20 forwards of 148 tokens. If any check fails, stop as fixed above.
3. Launch: `launch_pod.py /workspace/capability-screen-v1-olmo7b /workspace/olmo-3-7b-instruct <fuse UTC>`.
   - It refuses an unfrozen addendum, a dirty tree, a non-fixed output name, a used attempt, or too little session time.
   - It sets the child's environment (4 threads, the cuBLAS workspace, hash seed).
   - Its exit record binds the commit, source digests, console, environment, the manifest present at exit, the full output inventory, any stop records, and the captured manifest digest.
   - Attempt 2 (`…-attempt2`) runs only after the adjudicator accepts attempt 1 as a resource-only stop with an unchanged commit, sources, console and retained partial output. A retained guard fault excludes a retry, and a backstop stop must show an elapsed time that reached its backstop. Before spawning, the launcher also checks the proposed retry's interpreter, model directory, GPU, packages, Python, launcher, deadline and preflight against attempt 1, so a non-continuous retry is prevented, not merely rejected afterwards.
   - The launcher refuses to start without a passing CUDA preflight record, and binds that record's digest.
   - `check_launch_pod.py` runs 65 mocked controls, all passing.
4. Adjudicate on the pod: `adjudicate_pod.py /workspace/capability-screen-v1-olmo7b /workspace/olmo-3-7b-instruct`. It validates every exit record:
   - stop records equal the retained stop files, and a claimed resource stop must show measurements that cross its threshold;
   - the command is the fixed child command;
   - the launcher identity is the bound source, and the child environment is the fixed one;
   - the chronology fits the session deadline;
   - the CUDA preflight record is unchanged and passed;
   - between attempts, the commit, sources, launcher, deadline, interpreter, GPU, packages and Python are continuous.

   It checks that the final attempt exited 0 without timing out or any stop record, and that the manifest's commit and sources equal the launcher's. It checks that the captured manifest equals the retained manifest and the console's own report, and that scoring time fits inside the external lifetime. It runs the child's exact raw audit, with weights, and checks an exact sibling inventory.
5. Copy everything listed under Outputs to `D:/ic-data/`, then send "done" to the orchestrator.
6. Adjudicate off the pod, from a canonical checkout: `git clone -c core.autocrlf=false` at the recorded commit, then `adjudicate_pod.py D:/ic-data/capability-screen-v1-olmo7b D:/ic-data/olmo3-7b-instruct-tokenizer --weights-absent`.
   - The audit requires working-file bytes equal to the committed blobs.
   - Raw tensors, counts, answers and dispositions must match exactly.
   - A tolerance of 1e-9 applies only to the fields computed by CPU FP64 log-sum-exp reductions of retained BF16 logits: per-call `option_logp`, `mass` and `normalization_residual_nats`, and the gate margins, scores and log-probability shifts made from them. Permutation p-values, bootstrap bounds, counts, answers, flags and every other value stay exact.
   - The tolerance was measured before any OLMo output. On all 936 retained Qwen logit calls, 1, 2, 3 and 8 threads against 4 differed by at most 7.2e-15 in these fields, with no answer changed. The worst-case summation bound for 100,278 terms is about 1.1e-11.
   - Concept vectors and scales showed no thread variation. Off the pod, recomputed vectors must lie within 1e-12 of the retained ones, and scales within a relative 1e-12. The audit then replays with the pod's retained values, so every hook and delta check stays bitwise exact.
   - Linux-to-Windows reconstruction is untested until the first off-pod audit. A failure there is an audit-portability fault, and the pod's exact audit stands.
   - The pod's exact audit remains the primary record.

## Investigator freeze and execution identity

The freeze follows three review passes by the same independent reviewer: a review, a focused repair check, and a last focused check. All are archived with the investigator's answers. The final repairs were checked by software controls (96 and 65) but not re-reviewed; this is recorded as an unresolved limitation. The freeze changes status only.

- **Execution.** Execution uses the freeze commit, delivered as a git bundle; its hash is recorded in docs/decisions.md and in every manifest.
- **Material.** The committed blob is unchanged since v1 (LF SHA-256 `5987f400…`).
- **Remaining preconditions.** The owner's word to the orchestrator, then "ready to rent" from the investigator.

The run follows the pod procedure above in order: setup, CUDA preflight, launch, on-pod adjudication, copy-back, "done", then off-pod adjudication from a canonical clone. An independent result review that reconstructs results from the raw logits follows before any claim.
