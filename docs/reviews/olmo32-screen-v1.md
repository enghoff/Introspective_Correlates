# Independent review: OLMo 3.1 32B Instruct development screen v1

## Round 1

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions. It reviewed commit `4c2310c` (clean), revision 1 of [the addendum](../olmo32-screen-v1.md). The pinned interpreter would not start in its sandbox, so it reviewed the controls statically. It hashed the seven local non-shard 32B files (all match the pins) and confirmed the revision and 14-shard tree on the Hub, but could not fetch shard digests. No file was changed by the reviewer.

Verdict: ready to freeze after listed repairs (three high, four moderate findings).

### Prompt

```
You are an independent reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 4c2310c (clean). Read AGENTS.md first for the project's research-conduct rules.

Context. After four report readouts on OLMo 3 7B Instruct, the report-route reassessment (docs/report-route-reassessment-v2.md, revision 2, criticised in docs/reviews/report-route-reassessment-v2.md) recommended a bounded development screen on OLMo 3.1 32B Instruct. The screen reuses frozen instruments unchanged and needs an exhaustive decision table.

Under review (draft, not frozen):
- docs/olmo32-screen-v1.md: the proposal and execution addendum.
- The execution-layer change that lets the frozen code run on the 32B:
  - pilot/screen_olmo/olmo_profile.py: checkpoint selection by IC_OLMO_CHECKPOINT and the pinned 32B files;
  - pilot/screen_olmo/launch_pod.py, pilot/report_redesign/launch_redesign.py and pilot/graded_contrast/launch_graded.py: tagged output and preflight names, the selection passed in the child environment, and the addendum gate.
  Compare with the previous commit: git diff 6c8bcbe 4c2310c.
- New: pilot/olmo32_screen/setup_pod.sh, decide_olmo32.py (the 32B decision table and the descriptive 7B comparison) and check_olmo32.py (controls).

The investigator reports the following results in D:/ic-data/venv-olmo3:
- 29 new controls pass;
- all six inherited suites pass unchanged after the execution-layer change (counts in the addendum);
- the tokenizer preflights of the three frozen censuses pass on the pinned 32B tokenizer and template files, in D:/ic-data/olmo31-32b-instruct-tokenizer.
The interpreter may not start in your sandbox. If it does not, review statically and say so.

Questions:
1. Design.
   - Does the addendum carry out the reassessment's recommendation, including the exhaustive table, the fixed limits, the secondary readout, the comparability caveats and the authority wording?
   - Is running the three frozen censuses unchanged sound? That includes running v1 whole, with gate 3 descriptive, which departs from the reassessment's "Gate 3 is not included".
   - Is anything in the decision table missing, wrongly ordered, or a route to rescue a failure? Check, for example, the precedence of gate 1 over the graded result, and how a v1 gate-1 "fail_format_limited" is treated.
2. Execution-layer change.
   - Does the 7B behaviour stay exactly as frozen when IC_OLMO_CHECKPOINT is unset?
   - Is the 32B selection pinned correctly? Verify the revision and digests against the Hub if you can.
   - Can a census run, or be audited, under the wrong selection without failing? Consider the launcher, the child, the CUDA preflight, the on-pod adjudication and the off-pod audit.
   - Is the selection recorded in every place an auditor needs it?
   - Is the addendum gate in the launchers sufficient?
3. Fit and cost.
   - Is an 80 GB GPU with 150 GB of disk adequate for 64.5 GB of BF16 weights, eager attention and the gate-3 hooks?
   - Does a session of three sequential launches, each with its own CUDA preflight and adjudication, fit the launchers' deadline rules (900 s export reserve, 1,800 s minimum, 3,660 s backstop) inside a 3-hour fuse?
   - Is the $10 cap realistic?
3a. The decision code. Check decide_olmo32.py and its fixtures for correctness:
   - the secondary-readout logic;
   - the "agrees with primary" definition;
   - the comparison's pairing and bootstrap;
   - whether reading 7B-era summary fields could misclassify a 32B result.
4. Anything that would make a paid run uninterpretable or unauditable, or that the addendum overclaims.

Report: a verdict line (ready to freeze / ready to freeze after listed repairs / not ready); findings ranked by severity, each with file and line and a concrete failure scenario; and anything you could not check, with the reason.
```

### Review (verbatim)

**Verdict: ready to freeze after listed repairs.** The scientific screen is defensible, but checkpoint provenance, retry accounting and the combined decision need stronger safeguards before paid execution.

I reviewed clean commit `4c2310c3f494a2f40de779cd50d4a5699ea68ea7`, including the requested diff, using the repository’s review and instrument guidance. I wrote no files. Findings below are static unless stated otherwise.

1. **High — the final decision accepts unverified or mixed-checkpoint summaries.**  
   [decide_olmo32.py:51](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:51), [decide_olmo32.py:109](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:109).

   The decision tool reads ordinary summary JSON without checking manifests, checkpoint identities, census identities, completion, audit success or common run provenance. A 7B v1 summary and 7B redesign summary can therefore be combined with a passing 32B graded summary and produce a 32B `pass`. A summary whose subsequent raw audit failed can also remain eligible.

   The inherited child audits correctly check model identity, but their success is not a prerequisite enforced by this tool. Ignoring the old `next_action` strings is correct; trusting old disposition fields is safe only after authenticating the corresponding artifacts.

   **Repair:** add a combined execution-layer adjudication that binds each input summary to its trusted manifest and successful census audit, checks the expected checkpoint, and records all input digests. Bind and archive the 32B addendum and decision code too: neither is included in the inherited census source/input inventories. Keep the scientific scorers unchanged.

2. **High — a CUDA preflight can qualify the wrong checkpoint without detection.**  
   [cuda_preflight.py:100](D:/introspective-correlates/pilot/screen_olmo/cuda_preflight.py:100), [launch_pod.py:117](D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:117), [adjudicate_pod.py:98](D:/introspective-correlates/pilot/screen_olmo/adjudicate_pod.py:98). The other launchers/adjudicators share this weakness.

   The preflight verifies assets while executing, but its record retains only the model directory, software/device information and checks—not the selected model, revision or asset digests. Launch requires merely `passes` and `engineering_only`; adjudication binds the record’s bytes without establishing its checkpoint identity.

   **Failure scenario:** a genuine passing 7B preflight is placed under the 32B preflight filename. The launcher accepts it, the child genuinely runs 32B, and the combined audit can pass. The record cannot prove that 32B fit, repeatability and hook behavior were tested beforehand.

   **Repair:** record and validate checkpoint selection, model/revision, pinned assets, execution profile, source identity and GPU identity in the engineering preflight. Add wrong-selection controls that exercise launch and adjudication, rather than checking filenames alone.

3. **High — cumulative retry, repair and spending limits remain ambiguous.**  
   [olmo32-screen-v1.md:49](D:/introspective-correlates/docs/olmo32-screen-v1.md:49), [olmo32-screen-v1.md:61](D:/introspective-correlates/docs/olmo32-screen-v1.md:61), [decide_olmo32.py:53](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:53).

   The document permits a resource retry per census, a further resource-only session, and a reviewed repair rerun. It does not explicitly say whether the further session resets per-census allowances, whether completed censuses are reused, or whether the repair allowance is global. The stateless decision function cannot recognize exhausted allowances.

   **Failure scenario:** v1 validly fails gate 1, then another census produces no summary. Row 1 returns `incomplete` before inspecting the established failure. Without explicit carry-forward rules, the further session could repeat v1 and replace its failure. Also, `None` carries no evidence distinguishing a resource stop from a structural/nonfinite-output exception.

   **Repair:** freeze cumulative attempt counts, preserve every completed valid census, restrict resource continuation to unfinished work, specify treatment of simultaneous missing/invalid/failed components, and close after exhausted allowances. Retain valid findings when the *screen* is incomplete; “No scientific result” is too broad.

   The **$10 cap must cover all permitted sessions and repairs**, unless later spending requires a separate request. At the quoted rates, three hours on H100 SXM costs **$13.17 before storage**; two three-hour A100 SXM sessions cost **$13.14**. Use the actual SKU price and remaining cumulative budget to set the termination fuse. The current [RunPod pricing page](https://www.runpod.io/pricing) confirms those rates.

4. **Moderate — gate 3 has a decision role despite being called descriptive.**  
   [olmo32-screen-v1.md:32](D:/introspective-correlates/docs/olmo32-screen-v1.md:32), [decide_olmo32.py:57](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:57).

   Any nonempty v1 `computational_invalid_gates` invalidates the entire 32B screen. That includes a gate-3-only sham or repeat failure, although the frozen v1 scorer identifies affected gates separately.

   **Failure scenario:** gate 1 and the graded census pass, but a gate-3 sham differs. The screen becomes `invalid` and enters a paid repair path. Gate 3 therefore has an engineering veto.

   Running v1 whole is a reasonable development choice: it preserves the runner and does not create a scientific rescue channel. But it explicitly amends the reassessment’s “Gate 3 is not included”; it is more than something the reassessment merely “did not require.”

   **Repair:** explicitly adopt and justify that conservative veto, or confine gate-3 invalidity to the descriptive anchor when the other measurements remain independently valid. Record the prospective amendment and its resource consequences. A valid anchor miss must remain descriptive.

5. **Moderate — “secondary agrees with primary” compares against the overall disposition, including qualification failures.**  
   [decide_olmo32.py:81](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:81), [check_olmo32.py:134](D:/introspective-correlates/pilot/olmo32_screen/check_olmo32.py:134).

   **Failure scenarios:** categorical reporting and the graded readout both pass, but gate 1 fails; the code reports disagreement. Conversely, categorical reporting fails and the graded instrument fails its format control; the code reports agreement, although no qualified primary reporting result exists.

   **Repair:** distinguish overall screen disposition from graded-readout qualification. Report qualification concordance only where interpretable, with an explicit unavailable/not-comparable state. Add fixtures for gate-1 failure with both reporting readouts passing, and graded instrument failure.

   The categorical secondary calculation itself correctly combines the self report’s frozen pass flag with its own format control, independently of the record wording. Its uncertainty calculation additionally requires categorical qualification. That matches a natural reading of this addendum, but is stricter than the original redesign’s separately evaluated uncertainty criterion. State that conjunction explicitly and retain the underlying cannot-tell criterion result separately.

6. **Moderate — the deadline rules permit the session, but do not establish the claimed completion envelope.**  
   [olmo32-screen-v1.md:72](D:/introspective-correlates/docs/olmo32-screen-v1.md:72), [olmo32-screen-v1.md:79](D:/introspective-correlates/docs/olmo32-screen-v1.md:79), [launch_pod.py:153](D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:153).

   There is no intrinsic conflict between three short sequential launches and the rules. However, the last child must start by **8,100 seconds after a three-hour fuse begins**, leaving 1,800 seconds plus the 900-second export reserve. Three full 3,660-second backstops plus export require **11,880 seconds**, before setup, preflights or intermediate adjudications.

   **Failure scenario:** setup, two long children, repeated weight hashing and adjudication delay the third launch past that cutoff. It is correctly refused, leaving an incomplete screen. The “few minutes” scoring and 1–1.5-hour session estimates are unmeasured.

   **Repair:** label these as estimates and prescribe a prospective scheduling check using measured preflight throughput, remaining loads/hashes/audits and export time. Identify the actual external termination mechanism; launcher deadlines alone do not terminate setup, preflights or adjudication.

7. **Moderate — the freeze gate protects launcher entry, not every supported inference entry.**  
   [launch_pod.py:129](D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:129), [run_graded.py:95](D:/introspective-correlates/pilot/graded_contrast/run_graded.py:95), [run_redesign.py:92](D:/introspective-correlates/pilot/report_redesign/run_redesign.py:92).

   The new launcher checks are sufficient for the prescribed launcher path. Direct child invocation checks only the older frozen protocol.

   **Failure scenario:** with the 32B selection exported, an investigator uses an inherited direct-run command at this clean draft commit. Scientific inference can begin despite the draft addendum.

   **Repair:** enforce the selected addendum at child entry too, or provide and enforce one 32B session entry point. Add controls that actually attempt these entries under the draft status. The present gate control calls `require_frozen_clean` directly; it does not establish end-to-end enforcement.

The main scientific decisions otherwise follow the reassessment. Gate 1 correctly precedes every graded scientific outcome; both semantic failure and `fail_format_limited` close the screen, without inheriting the 7B answer-format redesign allowance. Graded instrument failure precedes primary failure, which precedes specificity failure. The secondary never rescues the primary. Development exposure, native-prompt confounding, cape’s unchanged exclusion rule and candidate-readout-only implications are appropriately disclosed. Authority wording correctly routes costed requests through the orchestrator.

The comparison implementation is mathematically appropriate **for authenticated, matching inputs**: it intersects usable families, pairs by family ID, subtracts before bootstrapping, and resamples family differences with both final readings already aggregated together. Its 10,000-draw percentile interval follows the inherited convention. The missing safeguard is identity/material validation, not the pairing arithmetic. A heterogeneous, reordered fixture would strengthen the current identity/constant-shift checks.

With the selection unset, the diff preserves the **7B model specification, numerical profile, dimensions, scoring and output names**. Literal execution-record equality is not preserved: `child_env` now includes `IC_OLMO_CHECKPOINT`. That is a sensible provenance change, but “exactly unchanged behavior” should be restricted accordingly. Genuine 32B census manifests audited under the 7B selection should fail the inherited model/revision/digest checks, both on and off pod. The weaknesses are the preflight and final summary-combination layers.

An **80 GB GPU is plausible** for approximately 60.1 GiB of BF16 weights and short, batch-one inference. Eager attention and these early-layer hooks do not inherently require another model-sized GPU allocation. **150 GB disk is plausible** with one weight copy, dependencies and modest retained outputs, provided caches and the export archive are included in the inventory. Host RAM also matters because the loader constructs the model on CPU before `.to(cuda)`; specify adequate host memory rather than GPU capacity alone. None of these fit claims has been measured here. The 148-token engineering preflight also does not establish worst-case memory use for the longest census input.

I could not independently execute the reported **29 new controls**, the six inherited suites, or the tokenizer preflights. The requested interpreter failed before startup with `No Python at ...PythonSoftwareFoundation.Python.3.12...python.exe`; consequently, fixtures and execution paths were reviewed statically.

I independently hashed **all seven local non-shard files**, and every digest matched `SPEC_32B`. The Hub confirms the [pinned revision](https://huggingface.co/allenai/Olmo-3.1-32B-Instruct/commit/ac0587e4a7744a551c059d8cd17ba220bc940dae) and its [14-shard, approximately 64.5 GB file tree](https://huggingface.co/allenai/Olmo-3.1-32B-Instruct/tree/ac0587e4a7744a551c059d8cd17ba220bc940dae). Individual blob/API retrieval failed through browsing, and direct network access failed, so I could not independently verify the 14 shard digests or establish remote provenance for the seven locally matching files. I performed no inference, billing verification or sealed-material inspection.

### Answers (investigator, revision 2)

All seven findings are accepted and repaired. The 32B controls rose from 29 to 60; the six inherited suites still pass (96, 65, 65, 65, 75, 65).

1. **Unverified or mixed-checkpoint summaries (high).** Accepted. `decide_olmo32.py` now authenticates each census before reading it: a successful adjudication record, the manifest digest and schema, the 32B model, revision and file digests, a clean tree, the summary bound in the manifest's file list, the exit records with the checkpoint selection in their child environment, and a commit common to all censuses. Each census is classed valid, invalid or missing. The decision record binds the addendum, the decision code and every input by digest. Controls reject ten kinds of mismatch, including a 7B summary placed among 32B ones.
2. **Wrong-checkpoint preflight (high).** Accepted. The CUDA preflight records the checkpoint, model, revision, profile and the digests of the model files it verified. Every launcher refuses a preflight whose identity differs from the selection, and every adjudicator rejects one when binding it. Controls show each 32B launcher refusing a genuine-format 7B record and accepting its own.
3. **Cumulative limits (high).** Accepted. Valid censuses are kept; one resource retry per census; one further session, only for missing censuses; one repair rerun for the whole screen; at most two sessions; $10 cumulative including storage, with each fuse set to min(3 h, (remaining budget − $0.50) ÷ booked rate). A valid decisive failure closes the screen whatever else is missing or invalid, and exhausted allowances close it (`closed_allowance_exhausted`). Valid findings are reported even when the screen is incomplete.
4. **Gate 3's veto (moderate).** Accepted, by confinement: only gate-1 invalidity invalidates the screen. Gate 2 or 3 invalidity is reported descriptively. The addendum now states plainly that running v1 whole amends the reassessment's "Gate 3 is not included", and why.
5. **Concordance (moderate).** Accepted. Concordance compares the categorical secondary with the graded qualification only where both are qualified results, and is otherwise `not_comparable`. The uncertainty conjunction is stated, and the separate cannot-tell criterion is reported. Fixtures cover gate-1 failure with both readouts passing, and graded instrument failure.
6. **Completion envelope (moderate).** Accepted. All timing and fit figures are labelled estimates. The census order is now primary first (graded, v1, redesign), and `run_session.sh` checks before each census that at least 3,600 s remain to the fuse, otherwise recording the census as skipped. The orchestrator's pod fuse is named as the external termination for setup, preflights and adjudication. Host RAM of at least 128 GB is specified because the loader builds the model on the CPU.
7. **Entry gate (moderate).** Accepted. Each child refuses a 32B run at entry unless the addendum is frozen, and `run_session.sh` is the single session entry point. Controls execute each child under the draft addendum and confirm the refusal (only while the addendum is a draft, so the probe cannot create files after freeze), plus a static check. The claim of unchanged 7B behaviour is restricted to everything except the recorded child environment.

Pending: a focused Codex re-check of revision 2 before freeze.
