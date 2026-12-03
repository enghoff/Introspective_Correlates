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

## Round 2: focused re-check of revision 2

3 December 2026. Reviewer: Codex CLI, fresh read-only prompt, commit `b4635c9` (clean). The pinned interpreter again failed to start in its sandbox, so the review is static. No file was changed by the reviewer.

Verdict: not ready to freeze. Findings 1, 2, 4 and 7 repaired; 3, 5 and 6 partly repaired; four required repairs (two high, two moderate).

### Prompt

```
You are an independent reviewer doing a focused re-check. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit b4635c9 (clean). Read AGENTS.md first for the project's research-conduct rules.

You reviewed revision 1 of the OLMo 3.1 32B development screen at 4c2310c and judged it "ready to freeze after listed repairs" with seven findings (three high, four moderate). Your review and the investigator's answers are in docs/reviews/olmo32-screen-v1.md. Revision 2 is docs/olmo32-screen-v1.md. Compare with: git diff 4c2310c b4635c9 (ignore docs/plan.md and docs/decisions.md except where they misstate the screen).

The changed code:
- pilot/olmo32_screen/decide_olmo32.py (authentication, decision table, secondary readout, concordance, 7B comparison), check_olmo32.py (60 controls), run_session.sh (new single session entry point), setup_pod.sh;
- pilot/screen_olmo/cuda_preflight.py (checkpoint identity in the preflight record);
- the three launchers and three adjudicators (launch_pod.py, launch_redesign.py, launch_graded.py; adjudicate_pod.py, adjudicate_redesign.py, adjudicate_graded.py): preflight identity checks;
- the three children (run_screen_olmo.py, run_redesign.py, run_graded.py): the addendum freeze check at entry;
- the three check_launch suites (fixture preflight records).

The investigator reports, in D:/ic-data/venv-olmo3: 60 olmo32 controls pass, and the six inherited suites pass (96, 65, 65, 65, 75, 65). The interpreter may not start in your sandbox; if it does not, review statically and say so.

Questions:
1. For each of the seven findings: is it repaired, partly repaired, or not repaired? Cite file:line.
2. Do the repairs introduce new defects? In particular:
   - Can run_session.sh misbehave: a census adjudicated against the wrong attempt directory, attempt 2 not adjudicated when it was the completing attempt, the shell continuing silently after a failure that should stop it, the scheduling check, the decision invocation's flags and arguments?
   - Does authentication in decide_olmo32.py read the same files the on-pod run writes (names, locations, the adjudication record's schema), so that an authentic session is not classed invalid or missing?
   - Is the decision table still exhaustive and correctly ordered after the cumulative-limit rows?
   - Does the child-entry freeze check change the frozen 7B behaviour when IC_OLMO_CHECKPOINT is unset?
3. Is revision 2 ready to freeze? If not, list only the repairs required before freeze, most severe first.

Keep the answer under 900 words.
```

### Review (verbatim)

**Verdict: not ready to freeze.** The main provenance repairs are sound, but session orchestration can turn resource withholding into computational invalidity, and an authenticated, computationally invalid redesign can crash the final decision.

I reviewed `b4635c9` and the requested diff read-only, following the repository’s review guidance. The pinned interpreter failed before startup (`No Python at …PythonSoftwareFoundation.Python.3.12…python.exe`), so I could not independently rerun the reported controls or inherited suites.

The seven original findings:

1. **Unverified/mixed-checkpoint summaries — repaired for the three 32B inputs.** Authentication checks adjudication evidence, manifest digest/schema/checkpoint, clean provenance, bound summary and exit records; `main` enforces a common commit and records input/code/addendum digests ([decide_olmo32.py:81](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:81), [218](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:218)). Names, locations and adjudication keys match the launchers, runners and adjudicators. I found no schema mismatch that rejects an authentic, normally completed session.

2. **Wrong-checkpoint preflight — repaired.** The preflight records selection, model, revision, verified file digests and profile; launchers and adjudicators check checkpoint identity ([cuda_preflight.py:84](D:/introspective-correlates/pilot/screen_olmo/cuda_preflight.py:84), [launch_pod.py:117](D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:117), [adjudicate_pod.py:99](D:/introspective-correlates/pilot/screen_olmo/adjudicate_pod.py:99); corresponding changes appear in both other pairs).

3. **Cumulative limits — partly repaired.** The limits and decisive-failure precedence are now explicit ([addendum:80](D:/introspective-correlates/docs/olmo32-screen-v1.md:80), [decide_olmo32.py:172](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:172)). However, the single session entry point neither accepts cumulative state nor passes the exhaustion flags. The decision also treats repair and further-session availability independently: after both paid sessions are consumed, unused repair allowance can still produce `invalid` with an action requesting a rerun.

4. **Gate 3 veto — repaired.** Only gate-1 computational invalidity affects the combined decision; gate-2/3 invalidity remains descriptive. The amendment is explicit ([decide_olmo32.py:161](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:161), [addendum:35](D:/introspective-correlates/docs/olmo32-screen-v1.md:35)).

5. **Secondary concordance — partly repaired.** Qualified primary outcomes and format qualification are correctly separated from overall screen disposition, and the uncertainty conjunction is explicit ([decide_olmo32.py:132](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:132)). But computationally invalid redesign summaries cause the new failure described below.

6. **Completion envelope — partly repaired.** Estimates, primary-first order, host RAM and external termination are clarified ([addendum:94](D:/introspective-correlates/docs/olmo32-screen-v1.md:94)). The fixed 3,600-second check does not use measured throughput or remaining audit/export work; invalid deadline parsing also fails open ([run_session.sh:21](D:/introspective-correlates/pilot/olmo32_screen/run_session.sh:21), [42](D:/introspective-correlates/pilot/olmo32_screen/run_session.sh:42)).

7. **Child-entry freeze gate — repaired.** All three children check the selected addendum before creating output ([run_screen_olmo.py:247](D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:247), [run_redesign.py:95](D:/introspective-correlates/pilot/report_redesign/run_redesign.py:95), [run_graded.py:98](D:/introspective-correlates/pilot/graded_contrast/run_graded.py:98)). With the selection unset, `ADDENDUM=None`, so this check preserves frozen 7B behavior.

Required repairs before freeze, most severe first:

- **High: preserve resource/missing classifications.** `run_session.sh` adjudicates even when the launcher refused to start or the final attempt resource-stopped, then writes `.failed` ([44–51, starting here](D:/introspective-correlates/pilot/olmo32_screen/run_session.sh:44)). Authentication gives `.failed` unconditional precedence, incorrectly returning `invalid` ([decide_olmo32.py:85](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:85)). Handle refusal, resource exit and backstop separately; retry eligibility must include the inherited backstop case, not just textual matching of exit 75.

- **High: make cumulative continuation concrete.** Carry retained valid results, consumed attempts, session count and repair state into execution and decision. Pass the corresponding flags and close when two sessions are exhausted. The present decision invocation’s positional argument is correct; omitted state flags are the problem ([run_session.sh:60](D:/introspective-correlates/pilot/olmo32_screen/run_session.sh:60)).

- **Moderate: handle invalid redesigns before concordance.** `decide` suppresses their secondary result but still calls `concordance`, which calls `secondary`. That accesses `uncertainty_option_qualifies`, absent from invalid redesign decisions, causing `KeyError` ([decide_olmo32.py:136](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:136), [187](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:187); [score_redesign.py:108](D:/introspective-correlates/pilot/report_redesign/score_redesign.py:108)). Return `not_comparable`.

- **Moderate: fail closed on orchestration errors.** Validate directory, imported names and timezone-aware fuse; propagate unexpected launcher/decision failures nonzero. Currently `set -uo`, `|| true`, and the final successful `echo` conceal failure from callers. Add measured scheduling and read-only-fixture shell coverage.

Passing `$A1` to adjudication is **correct**: each adjudicator discovers attempt 2 automatically. There is no wrong-attempt-directory defect. The scientific decision rows are exhaustive and correctly ordered for valid inputs; cumulative session exhaustion remains the missing constraint.

### Answers (investigator, revision 3)

All four required repairs are accepted. `check_olmo32.py` now passes 101 controls. Three deliberate faults each make it fail: failed-adjudication precedence, an allowed valid rerun, and the old concordance path.

1. **Preserve resource/missing classifications (high).** Accepted. The session runner, now `run_session.py`, adjudicates only a completed final attempt. It records a resource-only stop in `resource-<census>.json`, and a launcher refusal of attempt 1 in `skipped-<census>.json` with its reason. Attempt 2 is requested after any incomplete attempt 1, so the launcher's own rule decides, backstop included; there is no textual match on exit 75. Authentication no longer gives `.failed` precedence. A census without a passing adjudication is classed from its last exit record by the adjudicators' resource-only rule (`decide_olmo32.end_of`, which uses each adjudicator's `resource_breach`, `CLOCK_SLACK` and guard exit). A resource stop or backstop is therefore missing even beside a `.failed` file. A guard fault, an exit 75 without a recorded breach, any other end, or a completed run whose adjudication failed is invalid.
2. **Concrete cumulative continuation (high).** Accepted.
   - Each session writes `session.json`. Session 2 is started with `--prior` (session 1's record, bound by digest) and `--censuses`. It gives no attempt 2 to a census whose retry session 1 spent, and its decision is made off the pod.
   - `decide_olmo32.py` takes one or two session directories (`combine`). It refuses a session 2 that does not bind session 1, reruns a census valid in session 1, repairs more than one census or the redesign, reuses a spent retry, or runs a further session without a repair at another commit.
   - Both allowances are spent once two sessions exist, so `invalid` can no longer ask for a third session.
   - The decision lists the next session's candidates (further and repair).
3. **Invalid redesign before concordance (moderate).** Accepted. A redesign with disposition `invalid` gives `not_comparable`; a fixture without `uncertainty_option_qualifies` covers it.
4. **Fail closed (moderate).** Accepted.
   - The runner stops with exit status 2, before any census, on a fuse that is unparseable or lacks a UTC offset, unknown or incomplete arguments, another checkpoint selection, a missing repository, interpreter or model, or the wrong working directory. Imported launcher names come from the frozen launchers.
   - A preflight failure, launcher refusal, unadjudicated failure, failed adjudication or failed decision gives exit status 1, without stopping later censuses.
   - Scheduling now requires the larger of 3,600 s and 1.5 times the longest measured census block plus the 900 s export reserve.
   - Shell coverage is replaced by controls that drive the Python runner with a fake command runner.

Also changed in revision 3: the next-action strings now follow the owner's probe-first sprint direction of 2 December, fixed before any 32B output.

Pending: a last focused Codex check of revision 3 before freeze.
