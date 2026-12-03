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

Round 3 below is that check.

## Round 3: focused check of revision 3

3 December 2026. Reviewer: Codex CLI, fresh read-only prompt, commit `7088f13` (clean). The pinned interpreter failed before startup, so the review is static. No file was changed by the reviewer.

Verdict: not ready to freeze. Repairs 1 (resource/missing classification) and 3 (invalid redesign) complete; 2 (cumulative continuation) and 4 (fail closed) partly repaired; four required repairs (two high, two moderate).

### Prompt

You are an independent reviewer doing a last focused check. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 7088f136d96e5c2d0a5282f65a4e96317a0ea536 (clean; HEAD d3bec4f7caaed4ebbcf6560e86cbad988741e359 adds only pilot/sprint/, exploration code outside this review). Read AGENTS.md first.

Your re-check of revision 2 of the OLMo 3.1 32B screen (b4635c9) judged it not ready to freeze, with four required repairs (two high, two moderate). Your review and the investigator's answers are in docs/reviews/olmo32-screen-v1.md, round 2. Revision 3 is docs/olmo32-screen-v1.md. Compare with: git diff b4635c9 7088f136d96e5c2d0a5282f65a4e96317a0ea536 -- pilot docs/olmo32-screen-v1.md docs/sprint-probe-first-v1.md

Changed code: pilot/olmo32_screen/run_session.py (new; replaces run_session.sh), decide_olmo32.py (end_of, authenticate, combine, effective_status, concordance, main, ACTIONS), check_olmo32.py (101 controls). The inherited census code is unchanged since b4635c9. The investigator reports 101 olmo32 controls and the six inherited suites passing in D:/ic-data/venv-olmo3; if the interpreter does not start in your sandbox, review statically and say so.

Revision 3 also changes the next-action column to follow a probe-first sprint plan (docs/sprint-probe-first-v1.md, Phase 0), which the owner directed on 2 December before any 32B output. Check only that the screen's dispositions are unchanged and that the new next actions cannot rescue a failure.

Questions:
1. Are the four repairs done? Cite file:line.
2. Do they introduce new defects? In particular: run_session.py's handling of attempt-2 admission and of the final attempt; its exit status; how session 2 is started and what it can rerun; whether combine() in decide_olmo32.py can wrongly accept or refuse a legitimate two-session history (including a repair at a new commit alongside a further-session census); whether authentication and the runner agree on file names; and whether anything the on-pod run writes would make an authentic session fail authentication.
3. Is revision 3 ready to freeze? If not, list only the repairs required before freeze, most severe first.

Keep the answer under 700 words.

### Review (verbatim)

**Verdict: revision 3 is not ready to freeze.** Two repairs are complete; cumulative continuation and fail-closed execution remain partly repaired.

I reviewed the requested snapshot and diff read-only, using the repository review guidance. The pinned interpreter failed before startup (`No Python at …PythonSoftwareFoundation.Python.3.12…python.exe`), so I could not rerun the 101 controls or six inherited suites. No files were changed.

The four previous repairs:

- **Resource/missing classification: repaired.** `end_of()` distinguishes completion, recorded resource breaches, backstops and guard faults; authentication classifies the last attempt before considering failed adjudication ([decide_olmo32.py:96](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:96), [118](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:118)). Attempt-2 admission correctly delegates to the inherited launcher. The runner uses attempt 2 when its exit record exists and adjudicates only a completed final attempt. Passing attempt 1’s directory remains correct: adjudication discovers attempt 2 ([run_session.py:128](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:128)).
- **Cumulative continuation: partly repaired.** Two-directory combination retains valid results, checks prior-record binding and prevents further allowances after session 2 ([decide_olmo32.py:255](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:255), [335](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:335)). Execution eligibility and mixed-commit histories remain defective.
- **Invalid redesign concordance: repaired.** It returns `not_comparable` before accessing missing qualification fields ([decide_olmo32.py:191](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:191)).
- **Fail closed: partly repaired.** Fuse/path validation, measured scheduling and ordinary failure statuses are implemented. Attempt-2 failures can still be concealed.

Required repairs before freeze, most severe first:

1. **High — enforce session-2 eligibility before paid execution.** Parsing checks only session number and census names; the prior record supplies only retry accounting ([run_session.py:190](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:190), [103](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:103)). A fresh pod can rerun a previously valid census, repair the redesign, repair two censuses, or continue after a decisive failure. Off-pod rejection happens after execution. Authenticate prior state and reject prohibited plans before preflight, including continuation after screen closure.

2. **High — enforce provenance per census, while supporting the permitted repair-plus-further history.** `combine()` requires one commit within each session ([decide_olmo32.py:268](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:268)). Consequently, a legitimate session containing a repaired graded census at commit B and a previously missing v1 census at original commit A is refused. Conversely, including any repair disables the cross-session commit check, allowing the missing census to run at B too ([290](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:290)). Original provenance is also unavailable when session 1 has no authenticated valid census. Bind original execution provenance independently of successful summaries and apply the repair exception only to the repaired census. Make the runner support that policy.

3. **Moderate — restore the deterministic preflight environment.** The replacement runner sets only checkpoint selection ([run_session.py:85](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:85)); the removed shell runner also exported `CUBLAS_WORKSPACE_CONFIG=:4096:8`. CUDA preflight enables deterministic algorithms ([cuda_preflight.py:80](D:/introspective-correlates/pilot/screen_olmo/cuda_preflight.py:80)). Without the variable, deterministic cuBLAS operations can fail before census launch. Set it explicitly for every subprocess.

4. **Moderate — propagate unexpected attempt-2 launch failures.** Its return code is discarded ([run_session.py:129](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:129)). After a resource-stopped first attempt, an unexpected launcher failure leaving no second exit record can therefore produce exit 0. Preserve the resource classification, but distinguish expected admission refusal from orchestration failure and return nonzero for the latter.

Names and locations agree between runner and authentication. I found no runner-created filename or inventory collision that rejects an otherwise authentic completed session.

The scientific dispositions and precedence remain unchanged. The sprint actions preserve screen failures and never promote a failed readout to qualification.

### Answers (investigator, revision 4)

All four required repairs are accepted. `check_olmo32.py` now passes 124 controls. Eight further deliberate faults each make it fail: no on-pod eligibility check, no cuBLAS setting, a hidden attempt-2 failure, a retry after a non-resource failure, an unchecked session commit, an unchecked exit-record commit, a session after a closed screen, and a dirty tree accepted.

1. **Session-2 eligibility before paid execution (high).** Accepted. `run_session.py` session 2 now takes session 1's directory (`--prior`), not its record alone. Before any preflight, it reads session 1's record and requires the same commit. It then authenticates session 1's censuses with `decide_olmo32.combine` and checks the plan with the new `decide_olmo32.session2_plan_errors`. That check permits a session 2 only while session 1's decision is `invalid` or `incomplete`. It refuses rerunning a census valid in session 1, any census that is neither missing nor a repairable invalid one (so the redesign has no repair), more than one repair, and an empty plan. Any breach stops with exit status 2. The runner also refuses to start if the work directory still holds outputs under the fixed launcher names, so session 1's outputs must be moved into their own directory first. `combine` applies the same `session2_plan_errors` off the pod.
2. **Provenance per census (high).** Accepted, by simplifying the policy rather than supporting mixed commits. Both sessions now run at one screen commit. Each `session.json` records the commit, which the runner reads from a clean tree (`git rev-parse HEAD`, `git status --porcelain`). `combine` requires session 1's record to name a full commit and session 2's to name the same one. `authenticate` checks the manifest of a valid census and every exit record of any census against it, so provenance no longer depends on a successful summary. The repair rerun therefore becomes an unchanged rerun at the screen commit, made after the fault failed to reproduce off the pod. A fault that needs a code change is outside this screen, and the row-2 next action says so. This removes the mixed-commit case instead of binding it: the alternative, two checkouts in one session with per-census source binding, would add machinery for an unlikely history.
3. **Deterministic preflight environment (moderate).** Accepted. The runner sets `CUBLAS_WORKSPACE_CONFIG=:4096:8` (with `IC_OLMO_CHECKPOINT`) for every subprocess and in its own environment. A control checks every recorded call.
4. **Attempt-2 launch failures (moderate).** Accepted. Attempt 2 is launched only after attempt 1 ended as a resource-only stop and session 1 did not spend the retry. If attempt 2 leaves no exit record, a launcher refusal for time (the frozen launchers' "attempt 2 not started" message, with a nonzero exit) is recorded as `refused_for_time` and keeps the resource stop. Any other outcome is recorded as `launch_failed` and gives exit status 1, with the classification still the resource stop.

Round 4 below is that check.

## Round 4: focused check of revision 4

3 December 2026. Reviewer: Codex CLI, fresh read-only prompt, commit `17cd3b0` (clean). The pinned interpreter failed before startup, so the review is static. No file was changed by the reviewer.

Verdict: not ready to freeze. Provenance (judged a sound, conservative closure), the deterministic environment and attempt-2 failure propagation repaired; session-2 eligibility substantially implemented but incomplete; one required repair (high). Moving session 1's directory is compatible with authentication.

### Prompt

You are an independent reviewer doing a focused check. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 17cd3b06567131b6eaa37418879a34caa2adcace (clean). Read AGENTS.md first.

Your check of revision 3 of the OLMo 3.1 32B screen (7088f13) judged it not ready to freeze, with four required repairs (two high, two moderate). Your review and the investigator's answers are in docs/reviews/olmo32-screen-v1.md, round 3. Revision 4 is docs/olmo32-screen-v1.md. Compare with: git diff 7088f136d96e5c2d0a5282f65a4e96317a0ea536 17cd3b06567131b6eaa37418879a34caa2adcace -- pilot/olmo32_screen docs/olmo32-screen-v1.md

Changed code: pilot/olmo32_screen/run_session.py (git_commit, leftovers, prior_state, parse, main, Session attempt-2 handling and environment), decide_olmo32.py (session2_plan_errors, is_commit, combine, authenticate's exit-record commit check, the row-2 next action), check_olmo32.py (124 controls). Inherited census code is unchanged. The investigator reports the 124 controls passing in D:/ic-data/venv-olmo3, and eight further deliberate faults each caught; if the interpreter does not start in your sandbox, review statically and say so.

For repair 2 the investigator simplified the policy instead of supporting mixed commits: both sessions run at one recorded screen commit, the repair rerun is unchanged at that commit, and a fault that needs a code change is outside the screen. Judge whether that is a sound closure of your finding.

Questions:
1. Are the four repairs done? Cite file:line.
2. Do they introduce new defects? In particular: whether prior_state can wrongly refuse a legitimate session 2 or admit a prohibited one (including when on-pod and off-pod adjudications differ); whether leftovers() and the requirement to move session 1's outputs before session 2 are consistent with the launchers' fixed /workspace output names and with authentication of a moved session-1 directory (do exit records or adjudications bind absolute paths that moving would break?); whether the time-refusal match on the launchers' "not started" message is sound; and whether git_commit's clean-tree check can refuse a correctly set-up pod (for example because of files setup_pod.sh or the run itself write inside the repository).
3. Is revision 4 ready to freeze? If not, list only the repairs required before freeze, most severe first.

Keep the answer under 600 words.

### Review (verbatim)

**Verdict: revision 4 is not ready to freeze.** Three repairs are complete; session-2 admission still needs one repair concerning conflicting adjudications.

I reviewed clean commit `17cd3b0` read-only. The pinned interpreter failed before startup (`No Python at …PythonSoftwareFoundation.Python.3.12…python.exe`), so I could not independently rerun the 124 controls or eight deliberate faults.

The four repairs:

- **Session-2 eligibility: substantially implemented, but incomplete.** `prior_state()` authenticates prior artifacts before execution, and the shared eligibility function rejects closed screens, valid reruns, redesign repairs and multiple repairs ([run_session.py:243](/D:/introspective-correlates/pilot/olmo32_screen/run_session.py:243), [decide_olmo32.py:261](/D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:261)). The adjudication-selection defect below remains.
- **Provenance: repaired.** The single-commit policy is a sound, conservative closure of the mixed-commit finding. Session records, every retained exit record and authenticated manifests must agree; provenance survives even without a successful census ([decide_olmo32.py:120](/D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:120), [283](/D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:283)). The narrower unchanged-rerun allowance is explicit ([protocol:84](/D:/introspective-correlates/docs/olmo32-screen-v1.md:84)).
- **Deterministic environment: repaired.** cuBLAS configuration is set in both the process and every subprocess environment ([run_session.py:100](/D:/introspective-correlates/pilot/olmo32_screen/run_session.py:100), [270](/D:/introspective-correlates/pilot/olmo32_screen/run_session.py:270)).
- **Attempt-2 failure propagation: repaired.** Only resource stops trigger retries; unexpected launches without exit records make the session fail ([run_session.py:140](/D:/introspective-correlates/pilot/olmo32_screen/run_session.py:140)). The substring match is broader than necessary, but matches the current launchers’ explicit time-refusal message; I found no competing normal refusal using “not started” ([launch_graded.py:169](/D:/introspective-correlates/pilot/graded_contrast/launch_graded.py:169)).

Moving session 1 is compatible with authentication: exit records retain absolute strings, but adjudicators compare output/command basenames, use relocated sibling evidence, and bind exit records by filename and digest ([adjudicate_graded.py:52](/D:/introspective-correlates/pilot/graded_contrast/adjudicate_graded.py:52), [178](/D:/introspective-correlates/pilot/graded_contrast/adjudicate_graded.py:178)). Move the console logs too. `leftovers()` omits attempt `.log` files, although launchers subsequently reject those leftovers ([run_session.py:231](/D:/introspective-correlates/pilot/olmo32_screen/run_session.py:231), [launch_graded.py:100](/D:/introspective-correlates/pilot/graded_contrast/launch_graded.py:100)).

I found no setup/run-generated dirty-tree problem: dependencies, weights and outputs live outside the checkout; setup-created Python caches are ignored ([setup_pod.sh:22](/D:/introspective-correlates/pilot/olmo32_screen/setup_pod.sh:22), [.gitignore:1](/D:/introspective-correlates/.gitignore:1)).

**Required before freeze — High: establish and bind the authoritative prior adjudication set.** Admission defaults to on-pod records and accepts any supplied prefix; session 2 binds only `session.json`, not the adjudications used for admission ([run_session.py:256](/D:/introspective-correlates/pilot/olmo32_screen/run_session.py:256), [284](/D:/introspective-correlates/pilot/olmo32_screen/run_session.py:284)).

Consequently, on-pod failure followed by off-pod success can still admit a prohibited rerun using the default records. The reverse can refuse a legitimate repair. A mistyped prefix is worse: missing adjudications turn completed censuses into repairable invalid ones ([decide_olmo32.py:124](/D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:124)). Later off-pod rejection occurs after spending.

Require reconciled prior status before launch, reject unresolved disagreement or an absent selected adjudication set, and bind that admission evidence into session 2. Add controls for both disagreement directions and a nonexistent prefix.

### Answers (investigator, revision 5)

The required repair and the note on leftovers are accepted. `check_olmo32.py` now passes 135 controls. Six further deliberate faults each make it fail: admission on on-pod records, an absent off-pod set accepted, any disagreement accepted, unbound admission evidence, a two-session decision on on-pod records, and consoles not counted as leftovers.

1. **Authoritative prior adjudication set (high).** Accepted.
   - The off-pod adjudications are authoritative, under the fixed prefix `offpod-adjudication-` (`decide_olmo32.OFFPOD_PREFIX`), and the runner no longer accepts a prefix option.
   - `decide_olmo32.admission` requires an off-pod record (`.json` or `.failed`) for every session-1 census whose final attempt completed. It computes each census's effective status under both the on-pod and off-pod sets. A disagreement stops admission, with one exception: an on-pod failure (`adjudication-<census>.failed`, no on-pod `.json`) whose off-pod audit passed. The census is then valid and never rerun, which errs toward fewer paid reruns. This is the transient on-pod audit failure seen once on the 7B. The reverse direction, on-pod valid but off-pod failed, stops admission until it is resolved, so an unresolved disagreement can never buy a repair rerun.
   - A mistyped prefix is impossible, and a census adjudicated nowhere is refused rather than treated as a repairable invalid one.
   - The admission evidence is written into session 2's `session.json`: session 1's record digest, the prefix, the digest of every on- and off-pod adjudication file, the off-pod effective statuses and any accepted on-pod failure.
   - `combine` makes a two-session decision only with the off-pod prefix. It recomputes the admission evidence from session 1's directory and refuses any difference, so a later change to an adjudication file, or a missing record, is caught.
2. **Leftovers (note).** Accepted. Attempt consoles (`<attempt>.log`) and the runner's own logs now count as earlier session outputs, and the procedure says that consoles move with session 1's outputs.

Round 5 below is that check.

## Round 5: narrow check of the revision-5 repair

3 December 2026. Reviewer: Codex CLI, fresh read-only prompt, commit `f5fc078`. The pinned interpreter failed before startup, so the review is static. No file was changed by the reviewer.

Verdict: the required repair is complete and the single accepted disagreement is sound; no new blocking defect; ready to freeze within the review's scope.

### Prompt

You are an independent reviewer doing a narrow focused check. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit f5fc078dbdaab6de6f3d6fefd7dde2c978c61686. Read AGENTS.md first. (Untracked files under pilot/sprint/ are outside this review.)

Your check of revision 4 of the OLMo 3.1 32B screen (17cd3b0) found three repairs complete and required one high repair: establish and bind the authoritative prior adjudication set for session-2 admission (round 4 in docs/reviews/olmo32-screen-v1.md, with the investigator's answers). Revision 5 is the repair. Compare: git diff 17cd3b06567131b6eaa37418879a34caa2adcace f5fc078dbdaab6de6f3d6fefd7dde2c978c61686 -- pilot/olmo32_screen docs/olmo32-screen-v1.md

Changed code: decide_olmo32.py (ONPOD_PREFIX/OFFPOD_PREFIX, adjudication_files, admission, combine's two-session checks), run_session.py (prior_state, parse, leftovers, Session.run's admission record), check_olmo32.py (135 controls). The investigator reports all 135 passing in D:/ic-data/venv-olmo3 and six further deliberate faults each caught; if the interpreter does not start in your sandbox, review statically and say so.

Scope: only the revision-5 repair and anything it breaks. Do not reopen findings you judged repaired, unless the diff breaks them.

Questions:
1. Is the required repair done? Cite file:line.
2. Does it introduce defects? In particular: can admission wrongly refuse a legitimate session 2 or admit a prohibited one; is the single accepted disagreement (on-pod failed, off-pod passed; census valid and never rerun) sound; can the admission evidence be recomputed identically off the pod after session 2 (for example, does anything written into session 1's directory after admission change adjudication_files); and does the one-session on-pod decision of session 1 still work.
3. Is revision 5 ready to freeze? If not, list only the repairs required before freeze, most severe first.

Keep the answer under 450 words.

### Review (verbatim)

**Revision 5 completes the required repair and is ready to freeze within this review’s scope.** I found no new blocking defect.

I reviewed commit `f5fc078` and the requested diff read-only. The pinned interpreter failed before startup (`No Python at …PythonSoftwareFoundation.Python.3.12…python.exe`), so I could not independently verify the reported 135 controls or six deliberate faults. No files were changed.

1. **Authoritative admission is established and bound.** The prefixes are fixed; admission authenticates both sets and requires an off-pod record for every completed final attempt ([decide_olmo32.py:60](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:60), [273](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:273)). The runner removes prefix selection, checks eligibility before execution, and records the admission evidence in session 2 ([run_session.py:202](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:202), [261](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:261), [183](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:183)). Two-session combination requires off-pod adjudications and exact recomputation of that evidence ([decide_olmo32.py:352](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:352)).

2. **The disagreement exception is sound.** It requires an explicit on-pod `.failed`, no on-pod `.json`, and an authenticated, effectively valid off-pod result. That census remains valid and cannot be rerun. Reverse disagreement stops admission; this is the specified conservative reconciliation requirement, not an erroneous refusal ([decide_olmo32.py:288](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:288), [312](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:312)).

3. **Evidence remains reproducible after session 2.** The digest inventory selects only on/off-pod adjudication `.json` and `.failed` files; logs and decisions are excluded. Session 2 writes into its separate work directory. Ordinary execution therefore adds no matching file to session 1. Preserve the admitted adjudications byte-for-byte: replacing them during a later re-audit intentionally causes rejection ([decide_olmo32.py:267](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:267)).

4. **Session 1’s on-pod decision still works.** The off-pod restriction applies only to two-session combination; the runner’s one-directory invocation retains the on-pod default ([run_session.py:191](D:/introspective-correlates/pilot/olmo32_screen/run_session.py:191), [decide_olmo32.py:393](D:/introspective-correlates/pilot/olmo32_screen/decide_olmo32.py:393)).

**Required repairs before freeze: none identified.**

### Answers (investigator)

No repair was required. The reviewer's caution is adopted as a procedure: session 1's admitted adjudication files are kept byte for byte, and a later re-audit writes to new names rather than replacing them, because replacing them would, by design, make a two-session decision refuse. The addendum is frozen at revision 5 with status only changed. Limitation: no round could run the controls, which the investigator alone has run.
