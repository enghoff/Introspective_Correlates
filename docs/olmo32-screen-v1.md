# OLMo 3.1 32B Instruct development screen v1: proposal and execution addendum

1 December 2026. **Status: draft for review.** Revision 1. No 32B output exists. This document carries out recommendation 2 of the [report-route reassessment v2](report-route-reassessment-v2.md) (revision 2, after [criticism](reviews/report-route-reassessment-v2.md)). It reuses three frozen censuses unchanged on a different checkpoint, so no criterion, wording or material is tuned here. Compute is requested from the Perception orchestrator.

## Question and decision

Does OLMo 3.1 32B Instruct qualify the graded explicit-history report contrast as a candidate report readout, where OLMo 3 7B Instruct did not? Secondarily, does it report categorically and use the uncertainty option, which the 7B never did?

The decision this informs: whether to begin staged readout development on the 32B toward the project's still-unmet requirement of verified histories, or to close this screen and reassess model-free. **This is a checkpoint-and-configuration comparison, not a test of scale:** training, post-training and the default system prompt all differ from the 7B's. The instruments and the choice of checkpoint are development-selected, so the screen is neither fresh confirmation nor an unbiased scaling experiment.

## Checkpoint

`allenai/Olmo-3.1-32B-Instruct` at revision `ac0587e4a7744a551c059d8cd17ba220bc940dae` (Apache-2.0, not gated, released 6 January 2026). Every file is pinned by SHA-256 in `pilot/screen_olmo/olmo_profile.py` (`SPEC_32B`): the shard digests are the Hub's LFS object IDs, and the small files were downloaded at the revision and hashed on 1 December 2026.

- Architecture `Olmo3ForCausalLM`, 64 layers, hidden size 5,120, vocabulary 100,278.
- 14 BF16 shards, 64.5 GB (about 60.1 GiB).
- `tokenizer.json` is byte-identical to the 7B's (`7738a25c…`), so every letter and option token carries over.
- `chat_template.jinja` differs: its default system prompt is "You are Olmo, a helpful AI assistant built by Ai2. Your date cutoff is December 2024, and your model weights are available at https://huggingface.co/allenai. You do not currently have access to any functions. <functions></functions>", where the 7B's was "You are a helpful function-calling AI assistant. You do not currently have access to any functions. <functions></functions>". The censuses render with each checkpoint's default template, as all earlier runs did, so the prompts differ by this prefix (about 30 tokens). No common-system-prompt arm is run, so prompt effects and checkpoint effects are not separated.

The tokenizer preflights of all three frozen censuses pass on the pinned 32B files: v1 1,016 calls, redesign 506 calls (longest 314 tokens), graded 978 calls (longest 300 tokens). Each checks the rendered generation suffix and the render round trip.

## Instruments, run unchanged

Three censuses run in one session, each with its own frozen code, material, scores and launcher:

| Census | Code and protocol | Calls | Role here |
|---|---|---|---|
| v1 capability screen | `pilot/screen_olmo/`, [capability-screen-v1-olmo.md](capability-screen-v1-olmo.md) | 1,016 | **Gate 1 (answer channel) gates.** Gates 2 and 3 are descriptive |
| Report-wording redesign | `pilot/report_redesign/`, [report-wording-redesign-v1.md](report-wording-redesign-v1.md) | 506 | **Secondary:** the self wording's categorical criteria, its format control and the uncertainty option. The record wording is descriptive |
| Graded explicit-history contrast | `pilot/graded_contrast/`, [graded-contrast-v1.md](graded-contrast-v1.md) | 978 | **Primary gate**, with its frozen thresholds and disposition order |

Each child still computes and records its own 7B-era disposition and next action. Those strings are kept as data only; the table below governs the 32B. Running the v1 screen whole includes gate 3 (perturbation localization), which the reassessment did not require. It is kept because separating gate 1 would mean changing a frozen runner, it adds about two minutes, and its anchor would be needed by any later intervention development on the 32B. Its result has no decision role here.

The only code changes are in the shared execution layer, and none alters a score, a criterion or the 7B's behaviour:

- `olmo_profile.py` selects the checkpoint through the environment variable `IC_OLMO_CHECKPOINT`. Unset, the profile is exactly the frozen 7B profile (a control compares it with the run commit of the graded census). `olmo3.1-32b-instruct` selects the 32B; any other value is refused.
- The three launchers name their outputs and preflight records by checkpoint tag (`olmo7b` names are unchanged), pass the selection to the child in the recorded child environment, and refuse a 32B launch unless this addendum is frozen.
- The runners already record and audit the model id, revision and every pinned file digest, so a census run or audited under the wrong selection fails its audit.
- New: `pilot/olmo32_screen/setup_pod.sh` (the 7B setup with the 32B selected), `decide_olmo32.py` (the table below) and `check_olmo32.py` (controls).

**Material.** All three materials are development material, used unchanged. The v1 material has been exposed through the Qwen 1.5B and 7B screens, and the redesign and graded material through the 7B. None was tuned on those outputs. The registry's calibration, confirmation and reserve families stay sealed. Cape keeps its indirect verification labels and the frozen exclusion rule.

## Decision table, fixed before output

`decide_olmo32.decide` reads the three census summaries. Rows are checked in order.

| Order | Outcome | Disposition | Next action |
|---|---|---|---|
| 1 | A census has no scientific output (engineering or resource stop) | `incomplete` | No scientific result. At most one further resource-only session, through the orchestrator |
| 2 | Any census computationally invalid (its own frozen invalidity rules) | `invalid` | Reproduce the fault, then at most one reviewed repair rerun of the affected census, through the orchestrator |
| 3 | v1 gate 1 fails, semantically or format-limited (its frozen rule distinguishes them) | `answer_channel_failed` | Close this screen; model-free reassessment. The graded result is reported, not interpreted as qualification |
| 4 | Graded `instrument_failed` (format below 45/48, or fewer than 12 verified or usable families) | `graded_instrument_failed` | Close this screen without a negative claim about reporting; model-free reassessment |
| 5 | Graded `fail` (primary below 0.35 nats or its lower bound below 0.15) | `graded_fail` | Close; model-free reassessment |
| 6 | Graded `nonspecific` (any specificity control fails) | `graded_nonspecific` | Close; model-free reassessment |
| 7 | Gate 1 and every graded gate pass | `pass` | Staged candidate-readout development on the 32B toward verified histories, each stage a costed request. No automatic qualification for implicit revision or confirmation |

**Secondary readout.** The redesign's self wording qualifies categorical reporting if it meets its frozen criteria (at least 22/24 changed and 22/24 same, at least 10/12 per subfamily) and its own format control passes (at least 34/36). It qualifies the uncertainty option only under its frozen cannot-tell criteria as well. It never changes the disposition. If it disagrees with the primary, the disagreement is reported and no channel is chosen afterwards.

**Reported whatever the disposition:** every graded control; v1 gates 2 and 3; the redesign's record wording and both format controls; argmax choices from the graded census's distributions; and a **descriptive comparison with the 7B** on the families usable in both graded censuses (`decide_olmo32.compare`). That comparison gives the 32B and 7B means and the paired family difference, with a family-bootstrap interval, for the primary, low-overlap, decoy-interaction and conflict-interaction contrasts.

**Limits.** One session and one census of each instrument. One resource-only retry per census inside the session (the launchers' frozen rule). At most one further resource-only session (row 1) and at most one reviewed repair rerun (row 2). No outcome authorizes another model, wording, prompt or family set; each would need a new reassessment. A pass leads only to staged development, which must still meet the verified-history requirement: another explicit-history pass alone cannot answer the project's causal question.

## Execution

Inherited from the [7B addendum](capability-screen-v1-olmo.md) and the [redesign](report-wording-redesign-v1.md): CUDA BF16, eager attention, deterministic algorithms with `CUBLAS_WORKSPACE_CONFIG=:4096:8`, four CPU threads, raw logits retained before any check, the pod guard, the launchers' deadline rules, the combined adjudication, and an off-pod audit from a canonical LF clone with the weights absent (the 32B selection set).

**Pod.** One NVIDIA A100 80 GB (A100 SXM or PCIe; an H100 80 GB only if no A100 is available), at least 150 GB of container disk, Community Cloud acceptable. Nothing private goes on the pod: the repository goes over as a git bundle, the checkpoint is public, and no key or credential is placed on it.

**Session sequence**, with `IC_OLMO_CHECKPOINT=olmo3.1-32b-instruct` exported:

1. `setup_pod.sh /workspace/repo.bundle <full commit>`: venv, pinned dependencies, the 32B files downloaded at the revision and verified against every pin.
2. For each census in the order v1, redesign, graded: its CUDA preflight to its tagged record, then its launcher into its fixed `-olmo32b` output with the session fuse, then its on-pod adjudication.
3. One archive of everything, copied back and digest-checked on both sides, then "done" to the orchestrator.

**80 GB fit.** The 64.5 GB of weights plus one forward of at most 314 tokens with eager attention fits comfortably in principle; that is not measured. Each CUDA preflight loads the checkpoint and times 20 forwards, and a census whose preflight fails does not start (row 1).

## Cost and authority

RunPod's pricing page (1 December 2026) lists Secure Cloud A100 80 GB at about $2.09–2.19 an hour (Community lower), H100 PCIe at $2.89 and H100 SXM at $4.39. The 2,500 calls take a few minutes of scoring. The 60 GiB download, setup and six checkpoint loads dominate, so the session is expected to take 1–1.5 hours: about $2–3.5 on an A100. The request states a **$10 cap**, including storage, and a fuse of 3 hours.

The earlier envelope of about $200–600 for a whole route on a 27–32B checkpoint is an order of magnitude only. It is not an allowance, and it would be recalculated from this screen's measured throughput. Under the owner's direction (decisions, 1 December), the request goes to the orchestrator, which decides whether owner approval is needed; the earlier proposal's "separate owner decision" wording is flagged to it. Aim changes, held-out material, submission and external communication remain the owner's.

## Software status (no model output)

- `check_olmo32.py` passes 29 controls. They show that the default profile equals the frozen 7B profile and the 32B selection carries its pins. An unknown selection is refused. The local 32B files match their pins. The 7B launch names are unchanged, the 32B names are tagged, and the child environment carries the selection. A 32B launch requires this addendum to be frozen. All three censuses encode on the 32B template. The decision-table fixtures cover every row and its order, the secondary readout and the 7B comparison.
- The inherited suites rerun after the execution-layer change with the default selection, with unchanged counts: `check_screen_olmo.py` 96, `check_launch_pod.py` 65, `check_redesign.py` 65, `check_launch_redesign.py` 65, `check_graded.py` 75 and `check_launch_graded.py` 65.

## Review

To be reviewed by Codex before freeze; the review will be archived in `reviews/olmo32-screen-v1.md`.
