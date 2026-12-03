# OLMo 3.1 32B Instruct development screen v1: proposal and execution addendum

3 December 2026. **Status: frozen before neural inference.** Revision 5 (first drafted 1 December), after the [Codex review](reviews/olmo32-screen-v1.md) of revision 1 and its focused checks of revisions 2, 3, 4 and 5. No 32B output exists. This document carries out recommendation 2 of the [report-route reassessment v2](report-route-reassessment-v2.md) (revision 2, after [criticism](reviews/report-route-reassessment-v2.md)). It reuses three frozen censuses unchanged on a different checkpoint, so no criterion, wording or material is tuned here. Compute is requested from the Perception orchestrator.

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

Three censuses run in one session, each with its own frozen code, material, scores and launcher, in this fixed order so that the primary runs first:

| Order | Census | Code and protocol | Calls | Role here |
|---|---|---|---|---|
| 1 | Graded explicit-history contrast | `pilot/graded_contrast/`, [graded-contrast-v1.md](graded-contrast-v1.md) | 978 | **Primary gate**, with its frozen thresholds and disposition order |
| 2 | v1 capability screen | `pilot/screen_olmo/`, [capability-screen-v1-olmo.md](capability-screen-v1-olmo.md) | 1,016 | **Gate 1 (answer channel) gates.** Gates 2 and 3 are descriptive |
| 3 | Report-wording redesign | `pilot/report_redesign/`, [report-wording-redesign-v1.md](report-wording-redesign-v1.md) | 506 | **Secondary:** the self wording's categorical criteria, its format control and the uncertainty option. The record wording is descriptive |

Each child still computes and records its own 7B-era disposition and next action. Those strings are kept as data only; the table below governs the 32B.

**An amendment to the reassessment.** The reassessment said "Gate 3 is not included". This screen runs the v1 census whole, gate 3 included, because separating gate 1 would mean changing a frozen runner. Gate 3 adds about two minutes, and its anchor would be needed by any later intervention development on the 32B. Gate 3 has no decision role: a valid anchor miss is descriptive, and computational invalidity confined to gate 2 or gate 3 is also descriptive (row 2 below counts only gate 1's invalidity). So gate 3 cannot veto the screen or start a paid repair.

The code changes are in the shared execution layer and the new 32B tools. None alters a score or a criterion:

- `olmo_profile.py` selects the checkpoint through the environment variable `IC_OLMO_CHECKPOINT`. Unset, the model specification, numerical profile, dimensions and output names are exactly the frozen 7B ones (a control compares them with the graded census's run commit). Execution records do change in one respect: the recorded child environment now names the selection. `olmo3.1-32b-instruct` selects the 32B; any other value is refused.
- The three launchers name their outputs and preflight records by checkpoint tag (`olmo7b` names are unchanged) and pass the selection to the child in the recorded child environment. They refuse a 32B launch unless this addendum is frozen, and so do the three children at their own entry.
- The CUDA preflight now records the selection, model, revision, every pinned file digest and the execution profile. Each launcher refuses a preflight record that does not match the selected checkpoint, and each combined adjudicator rejects such a bound record.
- The runners already record and audit the model id, revision and every pinned file digest, so a census run or audited under the wrong selection fails its audit.
- New in `pilot/olmo32_screen/`:
  - `setup_pod.sh`: the 7B setup with the 32B selected;
  - `run_session.py`: the single session entry point, which carries state from a first session to a second;
  - `decide_olmo32.py`: authentication and the table below;
  - `check_olmo32.py`: the controls.

**Material.** All three materials are development material, used unchanged. The v1 material has been exposed through the Qwen 1.5B and 7B screens, and the redesign and graded material through the 7B. None was tuned on those outputs. The registry's calibration, confirmation and reserve families stay sealed. Cape keeps its indirect verification labels and the frozen exclusion rule.

## Decision table, fixed before output

**Authentication first.** `decide_olmo32.py` reads no result until it has authenticated the census. A census is **valid** only when all of the following hold:
- its combined adjudication passed on language-model evidence;
- the audited manifest digest matches the retained manifest;
- the manifest has the census's schema and names the pinned 32B model, revision and files;
- all three censuses share one clean run commit;
- the summary is the one the manifest binds;
- every bound exit record is unchanged and carries the 32B selection.

A census without a passing adjudication is classed from its last exit record by the adjudicators' own resource-only rule (guard exit 75 with a recorded resource breach, or the backstop). It is **missing** if that attempt was a resource-only stop, or if the census was never started (skipped for time, a failed CUDA preflight or a launcher refusal, recorded in `skipped-<census>.json`, or not run). It is **invalid** if its last attempt ended any other way, or completed but failed adjudication (`adjudication-<census>.failed`). Any authentication mismatch is an error, not a result. The decision record binds the addendum, the decision code, and each census's adjudication, manifest and summary by digest.

Rows are checked in order:

| Order | Outcome | Disposition | Next action |
|---|---|---|---|
| 1a | v1 valid and gate 1 fails, semantically or format-limited (its frozen rule distinguishes them) | `answer_channel_failed` | Close this screen and the sprint; no other checkpoint. Any graded result is reported, not interpreted as qualification |
| 1b | Graded valid and `instrument_failed` (format below 45/48, or fewer than 12 verified or usable families) | `graded_instrument_failed` | Close without a negative claim about reporting; the sprint continues with probe-first histories, without this readout |
| 1c | Graded valid and `fail` (primary below 0.35 nats or its lower bound below 0.15) | `graded_fail` | Close; the sprint continues with probe-first histories, without this readout |
| 1d | Graded valid and `nonspecific` (a specificity control fails) | `graded_nonspecific` | Close; the sprint continues with probe-first histories, without this readout |
| 2 | The graded census, or v1 gate 1, computationally invalid | `invalid` | Reproduce the fault off the pod. If it does not reproduce, the screen's single unchanged rerun of the affected census at the screen commit. A fault that needs a code change is outside this screen. After two sessions: `closed_allowance_exhausted` |
| 3 | The graded census or v1 missing | `incomplete` | The screen's single further session, for unfinished censuses only. After two sessions: `closed_allowance_exhausted` |
| 4 | Both valid, gate 1 passes, the graded census passes | `pass` | The graded contrast becomes the candidate report readout; the sprint continues with probe-first histories. No automatic qualification for implicit revision or confirmation |

The next-action column follows the owner's direction of 2 December and the [probe-first sprint plan](sprint-probe-first-v1.md), fixed before any 32B output: revision 2 sent every closing row to a model-free reassessment. `closed_allowance_exhausted` closes the screen, and the sprint continues unless gate 1 validly failed. Row 1 means that a valid decisive failure closes the screen whatever the other censuses show. Repairing or completing another census could not change the next action. The redesign's validity never changes the disposition.

**Secondary readout.** The redesign's self wording qualifies categorical reporting if it meets its frozen criteria (at least 22/24 changed and 22/24 same, at least 10/12 per subfamily) and its own format control passes (at least 34/36). For the uncertainty option, this screen requires the redesign's frozen cannot-tell criteria and categorical qualification together. That conjunction is stricter than the redesign, which evaluated the cannot-tell criteria separately, so the separate result is also reported. The secondary never changes the disposition. Its concordance with the primary is reported as "agree" or "disagree" only where both are qualified results: a valid graded census with disposition pass, fail or nonspecific, and a valid redesign whose self format control passed. Otherwise it is "not comparable". No channel is chosen afterwards.

**Reported whatever the disposition:** every graded control; v1 gates 2 and 3, including any invalidity confined to them; the redesign's record wording and both format controls; argmax choices from the graded census's distributions; and a **descriptive comparison with the 7B** on the families usable in both graded censuses (`decide_olmo32.compare`). That comparison gives the 32B and 7B means and the paired family difference, with a family-bootstrap interval, for the primary, low-overlap, decoy-interaction and conflict-interaction contrasts.

**Cumulative limits for the whole screen:**
- **Censuses.** One census of each instrument. A census that completed validly is kept and never rerun.
- **Retries.** Each census allows the launchers' one resource-only retry (attempt 2) over the whole screen, not per session.
- **Further session.** At most one, which runs only the censuses that are missing.
- **Repair rerun.** At most one, global, of one graded or v1 census, unchanged at the screen commit, after the fault failed to reproduce off the pod.
- **Sessions.** At most two paid sessions in all, both at the one screen commit, which each `session.json` records; every exit record and manifest must carry it. Session 2 binds session 1's `session.json` by digest and is permitted only while session 1's decision is `invalid` or `incomplete`. It may run only the censuses session 1 left missing, plus at most one graded or v1 census session 1 left invalid. A census whose retry was used in session 1 gets no attempt 2 in session 2. Session 2 is admitted on session 1's **off-pod** adjudications (`offpod-adjudication-<census>.json`, or `.failed`), which the investigator writes into session 1's directory and which must exist for every census whose final attempt completed. A disagreement with the on-pod adjudication is accepted only where the off-pod audit passed and the on-pod one failed, as happened once on the 7B; the census is then valid and never rerun. Any other disagreement stops admission. The runner enforces admission and these rules on the pod before any paid census (`decide_olmo32.admission` and `session2_plan_errors`) and writes the admission evidence (statuses and the digest of every adjudication file) into session 2's record. Off the pod, `decide_olmo32.py` makes a two-session decision only on the off-pod adjudications. It recomputes the admission evidence, refuses any difference, and after two sessions treats both allowances as spent.
- **Budget.** A cumulative cap of **$10**, all sessions and storage included.

No outcome authorizes another model, wording, prompt or family set; each would need a new reassessment. A pass leads only to staged development, which must still meet the verified-history requirement: another explicit-history pass alone cannot answer the project's causal question.

## Execution

Inherited from the [7B addendum](capability-screen-v1-olmo.md) and the [redesign](report-wording-redesign-v1.md): CUDA BF16, eager attention, deterministic algorithms with `CUBLAS_WORKSPACE_CONFIG=:4096:8`, four CPU threads, raw logits retained before any check, the pod guard, the launchers' deadline rules (900 s export reserve, at least 1,800 s for a child, a backstop of min(3,660 s, remaining)), the combined adjudication, and an off-pod audit from a canonical LF clone with the weights absent and the 32B selection set.

**Pod.** One NVIDIA A100 80 GB (SXM or PCIe; an H100 80 GB only if no A100 is available), at least 150 GB of container disk, and at least 128 GB of host RAM, because the loader builds the BF16 model in host memory before moving it to the GPU. Community Cloud is acceptable. Under the sprint approval of 3 December, the screen runs on the sprint's pod with its network volume mounted at `/workspace`, so the weights stay for the sprint; that may need Secure Cloud, and the container disk can then be smaller. Nothing private goes on the pod: the repository goes over as a git bundle, the checkpoint is public, and no key or credential is placed on it.

**Session.** `setup_pod.sh /workspace/repo.bundle <full commit>` installs the environment and downloads and verifies the pinned 32B files. Then `run_session.py <fuse> 1` is the single entry point; a second session is `run_session.py <fuse> 2 --prior <session-1 directory> --censuses <names>`. The launchers' output names are fixed under `/workspace`, so before session 2, session 1's outputs, consoles and logs are moved into their own directory, which holds the off-pod adjudications and is the one passed as `--prior`. The runner sets `IC_OLMO_CHECKPOINT` and `CUBLAS_WORKSPACE_CONFIG=:4096:8` for every subprocess. It refuses to start, with exit status 2, on any of these:
- a fuse without a UTC offset, invalid arguments or another checkpoint selection;
- a missing repository, interpreter or model;
- a dirty tree;
- earlier session outputs under the fixed names in the work directory;
- in session 2, a session-1 record at another commit, session-1 censuses that do not authenticate, a session 1 that is not admissible on its off-pod adjudications, or a plan that the cumulative limits do not permit.

For each planned census in the order graded, v1, redesign, it does the following:
1. A scheduling check: the census starts only if the time left to the fuse is at least the larger of 3,600 s and 1.5 times the longest census block measured so far in the session plus the 900 s export reserve. Otherwise it is skipped and recorded.
2. Its CUDA preflight to its tagged record. A failed preflight skips the census.
3. Attempt 1 through its launcher. If the launcher leaves no exit record, it refused, and the census is skipped with its reason.
4. Attempt 2 only if attempt 1 ended as a resource-only stop (including the backstop) and the census has not used its retry in session 1; the launcher also checks its own admission rule. A launcher refusal for time leaves the resource stop. Any other attempt-2 launch that leaves no exit record is recorded and fails the session.
5. The final attempt is classified as described above. A completed attempt is adjudicated, to `adjudication-<census>.json` or `adjudication-<census>.failed`. A resource-only stop is recorded in `resource-<census>.json` and not adjudicated. Any other end is left unadjudicated, and authentication classes it invalid.

`session.json` records the session, its commit, each census's outcome, attempts used and block time. In session 1, `decide_olmo32.py` then writes the on-pod decision; a session-2 decision needs both sessions and is made off the pod. The exit status is 0 only if every planned census was adjudicated, skipped for time or resource-stopped, and the session-1 decision was written; any preflight failure, launcher refusal, failed attempt-2 launch, unadjudicated failure, failed adjudication or failed decision gives 1. Everything is archived, copied back and digest-checked on both sides, and then the orchestrator is told "done". Off the pod, each census whose final attempt completed is re-audited from a canonical clone, into `offpod-adjudication-<census>.json` (the adjudicator's output when it passes) or `.failed` (its output tail otherwise) in the session's directory. The decision is recomputed from those adjudications (`--adjudication-prefix offpod-adjudication-`).

**Termination.** The orchestrator's pod fuse is the external termination mechanism. It ends setup, preflights, adjudication and the archive step as well as the children. The launchers' deadlines bound only the children.

**Fit and timing are estimates, not measurements.** The 60.1 GiB of BF16 weights plus one forward of at most 314 tokens with eager attention should fit in 80 GB. Each CUDA preflight loads the checkpoint and times 20 forwards of a 148-token prompt; a census whose preflight fails does not start. That prompt does not establish worst-case memory for the longest input; the census's own guard does. Scoring at 7B-like rates would take minutes, but this is unmeasured on the 32B. The session's length is dominated by the download, setup, six checkpoint loads and three on-pod weight rehashes. The scheduling check, not the estimate, decides whether a census starts.

## Cost and authority

RunPod's pricing page (1 December 2026) lists Secure Cloud A100 80 GB at about $2.09–2.19 an hour (Community lower), H100 PCIe at $2.89 and H100 SXM at $4.39. The session is estimated, not measured, at 1–2 hours: about $2–4.50 on an A100. The cap is **$10 cumulative** for the whole screen, storage included; the sprint's network volume is paid under the sprint's own cap. Each session's fuse is set from the booked GPU's actual rate and the remaining budget: at most 3 hours, and never more than (remaining budget − $0.50 for storage) ÷ hourly rate. At $2.19 an hour, a first session's fuse is therefore 3 hours ($6.57), leaving about $3 for any further session. An H100 SXM booking would have a fuse of about 2 hours.

The earlier envelope of about $200–600 for a whole route on a 27–32B checkpoint is an order of magnitude only. It is not an allowance, and it would be recalculated from this screen's measured throughput. Under the owner's direction (decisions, 1 December), the request goes to the orchestrator, which decides whether owner approval is needed; the earlier proposal's "separate owner decision" wording is flagged to it. Aim changes, held-out material, submission and external communication remain the owner's.

## Software status (no model output)

- `check_olmo32.py` passes 135 controls:
  - the default profile equals the frozen 7B profile, the 32B selection carries its pins, an unknown selection is refused, and the local 32B files match their pins;
  - the 7B launch names are unchanged, the 32B names are tagged, the child environment carries the selection, and a 32B launch requires this addendum to be frozen;
  - every launcher under the 32B selection refuses a 7B preflight record and accepts its own; every adjudicator binds the preflight identity;
  - while the addendum is a draft, all three children refuse a 32B run at entry;
  - all three censuses encode on the 32B template;
  - authentication accepts an authentic 32B census and rejects ten kinds of mismatch. It classes a resource-only stop or backstop as missing even beside a failed adjudication, and an unrecorded exit 75, a guard fault, any other end or a failed adjudication of a completed run as invalid;
  - the two-session rules: session 2 must bind session 1 and keep its commit (its record, manifests and exit records, including those of unfinished censuses); it may not follow a decisive failure or a complete screen, rerun a valid census, repair two censuses or the redesign, or reuse a spent retry; a repair and a further census may run together at the screen commit; and a census still missing after it closes the screen;
  - admission: session 2 is refused when a completed run lacks an off-pod adjudication or was adjudicated nowhere, or when the on-pod audit passed but the off-pod one failed. It is accepted, with the census valid and never rerun, when only the on-pod audit failed. The evidence names every adjudication file. A two-session decision refuses the on-pod prefix, a session 2 without admission evidence, and an adjudication file changed after session 2;
  - the runner's on-pod checks: a permitted session-2 plan binds session 1 and its admission evidence; attempt consoles count as leftovers; an adjudication-prefix option is refused; a valid rerun, another commit, a closed screen, session 1's outputs left in the work directory and a dirty tree each stop it with status 2;
  - the session runner, driven by a fake command runner: completed, resource-stopped, backstopped, failed and refused attempts, scheduling and preflight skips, a failed adjudication, the retry spent in session 1, no retry after a non-resource failure, a time refusal of attempt 2 and an unexpected attempt-2 launch failure, the recorded commit and deterministic cuBLAS setting, the exit status, and refusal of bad fuses and arguments. Seventeen deliberate faults each make the suite fail: failed-adjudication precedence, a valid rerun allowed, the old concordance path, and, in revision 4, no on-pod eligibility check, no cuBLAS setting, a hidden attempt-2 failure, a retry after a non-resource failure, an unchecked session commit, an unchecked exit-record commit, a session after a closed screen, and a dirty tree accepted; and, in revision 5, admission on on-pod records, an absent off-pod set accepted, any disagreement accepted, unbound admission evidence, a two-session decision on on-pod records, and consoles not counted as leftovers;
  - the decision fixtures cover every row and its precedence, the exhausted allowances, descriptive gate-3 invalidity, the secondary readout and its concordance cases, and the 7B comparison on heterogeneous, reordered families.
- The inherited suites rerun with the default selection and all pass: 96 port, 65 v1 launcher and adjudicator, 65 redesign, 65 redesign launcher, 75 graded and 65 graded launcher controls.

## Review

Codex reviewed revision 1 as ready to freeze after listed repairs: three high and four moderate findings, all adopted in revision 2. Its focused re-check of revision 2 found four of the seven repaired and three partly repaired, and judged it not ready to freeze: two high and two moderate repairs, all adopted in revision 3. Its focused check of revision 3 found two repairs complete and two partly repaired, and judged it not ready to freeze: two high and two moderate repairs, all adopted in revision 4. Its focused check of revision 4 found three of those complete, judged the single-commit policy a sound closure, and required one high repair to session-2 admission, adopted in revision 5. Its narrow check of the revision-5 repair found it complete and sound, with no new blocking defect, and judged revision 5 ready to freeze. All five rounds and the answers are in [reviews/olmo32-screen-v1.md](reviews/olmo32-screen-v1.md).

## Investigator freeze and execution identity

The freeze follows five passes by the same independent reviewer (Codex CLI): a review, three focused repair checks and a narrow check of the last repair. All are archived with the investigator's answers. The reviewer could not start the pinned interpreter in any round, so every review was static; the software controls were run by the investigator only. This is recorded as a limitation. The freeze changes status only.

- **Execution.** Both sessions use the freeze commit, delivered as a git bundle. Its hash is recorded in docs/decisions.md, in each `session.json` and in every manifest and exit record.
- **Material.** Unchanged committed blobs, as LF SHA-256: v1 `pilot/screen/material-v1.json` `5987f400…`, redesign `pilot/report_redesign/material.json` `8bca8cd7…`, graded `pilot/graded_contrast/material.json` `228f8998…`.
- **Decision and session code.** LF SHA-256 at the freeze commit: `decide_olmo32.py` `5d3fc53c…`, `run_session.py` `90a8a6b7…`, `setup_pod.sh` `77094935…`, `olmo_profile.py` `ad32d952…`.
- **Remaining preconditions.** "Frozen" to the orchestrator, which rents the pod. The orchestrator has the owner's approval for the screen's $10 cap and, from 3 December, for the sprint's volume.

An independent result review that reconstructs results from the raw logits follows before any claim.

## Changes from revision 4

1. **Authoritative admission evidence.** Session 2 is admitted on session 1's off-pod adjudications, which must exist for every census whose final attempt completed. An on-pod/off-pod disagreement stops admission unless only the on-pod audit failed, which leaves the census valid and not rerun. The runner has no adjudication-prefix option. Session 2's record carries the admission evidence, and a two-session decision, made only on off-pod adjudications, recomputes and compares it.
2. **Leftovers.** Attempt consoles and the runner's logs count as earlier session outputs.

## Changes from revision 3

1. **Session-2 eligibility on the pod.** `run_session.py` takes session 1's directory, authenticates it with `decide_olmo32`, and refuses a plan that the cumulative limits do not permit before any preflight or paid census. That covers a rerun of a valid census, a repair of the redesign, two repairs, and any session after a decisive failure or a complete screen. It also refuses session-1 outputs left in the work directory.
2. **One screen commit.** Both sessions run at the commit that session 1 records; the runner checks it and a clean tree before starting. Authentication binds every census to it through its manifest and exit records, including censuses that did not finish. The repair rerun is therefore an unchanged rerun after a fault that did not reproduce off the pod, and a fault that needs a code change is outside this screen. This replaces revision 3's "reviewed repair commit", which left mixed-commit histories unbound.
3. **Deterministic environment.** `CUBLAS_WORKSPACE_CONFIG=:4096:8` is set for every subprocess, as the removed shell runner did.
4. **Attempt-2 failures surface.** Attempt 2 is launched only after a resource-only stop. A refusal for time is recorded and keeps the resource stop; any other launch that leaves no exit record fails the session.

## Changes from revision 2

1. **Resource stops stay missing.** The session runner adjudicates only a completed final attempt. Authentication classes a census without a passing adjudication from its last exit record by the adjudicators' resource-only rule, so a resource stop or backstop is missing even if an adjudication was attempted, and attempt 2 follows any incomplete attempt 1 for the launcher to admit or refuse.
2. **Cumulative state is carried.** `run_session.py` replaces `run_session.sh`. Session 2 binds session 1's record and honours a spent retry; `decide_olmo32.py` takes both session directories, enforces the further-session and repair rules, and spends both allowances after two sessions.
3. **Invalid redesign.** Concordance returns `not_comparable` for a computationally invalid redesign instead of failing.
4. **Fail closed.** Bad fuses, arguments, selections or paths stop the session before any census. Unexpected failures give a nonzero exit status, and the scheduling margin grows with the longest measured census block.
5. **Next actions.** These follow the probe-first sprint plan of 2 December instead of a model-free reassessment.

## Changes from revision 1

1. **Authenticated decision.** `decide_olmo32.py` authenticates each census before reading it: adjudication, manifest, checkpoint, common commit, bound summary and exit records. It binds every input and itself by digest.
2. **Preflight identity.** The CUDA preflight records the checkpoint, revision, file digests and profile. Launchers and adjudicators reject a record for another checkpoint.
3. **Cumulative limits.** Valid censuses are kept. One retry per census, one further session for missing censuses only, one global repair rerun, at most two sessions, and $10 cumulative, with each fuse set from the booked rate and the remaining budget. A valid decisive failure closes the screen whatever else is missing or invalid, and exhausted allowances close it.
4. **Gate 3.** The amendment to the reassessment is explicit, and gate 2 or 3 invalidity is descriptive.
5. **Concordance.** The secondary is compared with the graded qualification only where both are qualified results. The uncertainty conjunction is stated, and the separate cannot-tell criterion is reported.
6. **Scheduling.** The census order is now primary first. There is a scheduling check before each census, the external termination mechanism is named, host RAM is specified, and all timing and fit figures are labelled as estimates.
7. **Entry gate.** The children refuse a 32B run at entry while the addendum is a draft, and `run_session.sh` is the single session entry point. The "unchanged 7B behaviour" claim is restricted to everything except the recorded child environment.
