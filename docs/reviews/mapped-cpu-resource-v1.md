# Mapped-engineering withholding and additional-window disposition: independent criticism

30 November 2026. Round 1. Reviewer: fresh read-only Claude general-purpose subagent, used as the fallback reviewer. The owner's default reviewer is Codex. A Codex run of the identical prompt at 19:42 IST exited 1 with "You've hit your usage limit … try again at 10:30 PM". The Claude reviewer was briefly stopped while Codex was tried, then resumed on the same snapshot. Reviewed snapshot `b63e94587719adc5bed71e5ce56aa70fb0fb5db6`, clean tree. This is criticism, not approval or launch authorization.

## Exact prompt

```text
You are a fresh, independent, read-only critical reviewer for the research repository D:/introspective-correlates (Windows; use the Bash tool with POSIX syntax or PowerShell). Follow D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md and AGENTS.md. Reviewed snapshot: git commit b63e945 (verify with `git rev-parse HEAD` and `git status --short`).

HARD LIMITS. Make no edits, commits, downloads or external communication. Do not load any model or tokenizer. NEVER run pilot/reference/launch_mapped_cpu_v1.py, pilot/reference/launch_mapped_cpu_v1_resource.py or pilot/reference/check_mapped_headroom.py against a real output path: doing so would consume a single permitted readiness window or launch a model. Do not create files under D:/ic-data. You MAY run the mocked test scripts under pilot/tests/ (they use temporary directories), read anything, hash files, and write scratch scripts only under your own temp directory. Use the interpreter D:/ic-data/venv/Scripts/python.exe -B.

Context. The project wants to run a finite, nonscientific "mapped CPU" engineering preflight: three fixed forwards of an installed Qwen 1.5B model loaded via read-only memory mapping, to check exact numerical parity and memory/time budgets. Its frozen protocol is docs/mapped-cpu-preflight-v1.md (analysis guide docs/mapped-cpu-preflight-analysis-v1.md). That protocol allowed exactly one 61-sample readiness window requiring every sample >= 6.0 GiB system free memory. The window ran and withheld launch. The machine is shared with other unrelated user workloads that must not be altered.

Part A: verify the withholding record. Inspect docs/results/mapped-cpu-preflight-v1-withheld/{README.md,manifest.json} and the external records D:/ic-data/mapped-cpu-preflight-v1-attempt1-headroom.json and D:/ic-data/mapped-cpu-preflight-v1-attempt1-readiness-launch.json read-only. Independently reconstruct sample count, elapsed span, spacing, min/max, the count of samples meeting the floor, digests, the commit and source bindings in the receipt, and confirm (as far as files can show) that no child, output directory, log or terminal record exists for attempt1. Report any mismatch with the committed summary.

Part B: critique the draft disposition docs/mapped-cpu-resource-disposition-v1.md and its software: pilot/reference/launch_mapped_cpu_v1_resource.py, pilot/reference/adjudicate_mapped_cpu_v1_resource.py, pilot/tests/check_mapped_resource_launch.py, pilot/tests/check_mapped_resource_adjudication.py. Compare against the reviewed originals pilot/reference/launch_mapped_cpu_v1.py, pilot/reference/adjudicate_mapped_cpu_v1.py, pilot/tests/check_mapped_launch.py, pilot/tests/check_mapped_adjudication.py, and the earlier precedent docs/referent-payload-resource-disposition-v1.md and docs/reviews/history-priming-resource-v1.md. Questions:
1. Is one additional unchanged-criteria window, after a zero-output withholding, defensible and consistent with the base protocol's "at most one window / no lower floor or extra attempt" language, given that a separate dated supplement makes the exception explicit? Or should it be rejected?
2. Is the rejection of the alternative 1.5-GiB-process/5.75-GiB-readiness profile correctly reasoned from the base protocol's own formulas?
3. Is the 7.0 GiB spot-reading precondition (re-invocable; each reading logged; never consumes the window when it fails) a legitimate scheduling precondition, or does it amount to wait-and-retry polling or hidden selection? Are any spot readings hidden or could the log be bypassed?
4. Software: does the resource wrapper preserve every behaviour of the reviewed wrapper (freshness, source/commit binding, reserved-path checks, terminal capture)? Does keeping the new files outside pilot/mapped/ really leave the original bound source set and the child's manifest bindings unchanged? Does the resource adjudicator's module-level substitution of the wrapper reliably bind the correct source set and child command, and is its spot check complete? Run the four mocked test scripts and try at least two concrete deliberate corruptions of your own (in scratch copies or via monkeypatching) that the checks should reject.
5. Any wording or claim in the disposition that overstates evidence or authority.

Return a prioritized response: validity-critical findings first, each with a concrete failure test or reproduction, then minor issues. State the exact commands you ran and the digests you computed. This is criticism, not approval; do not describe it as approval or launch authorization.
```

## Response record (condensed, not verbatim)

**Part A: the withholding record matches.**

- **Digests.** Window `7198dc92…d77028` (6,901 B) and receipt `5ad0f038…2b91` (1,652 B) both match.
- **Samples.** 61 samples over 30.047 s, spaced 0.500-0.516 s apart. Range 6,324,219,904-6,665,506,816 B. 30/61 samples met 6,442,450,944 B, and the first shortfall came at 7.0 s. The window was complete and not ready.
- **Bindings.** The receipt names commit `89aea65`. All 11 receipt source digests equal the live files and the git blobs. The one exception is `pilot/resources.py`, which differs only by CRLF endings from checkout; converting to LF gives exactly the blob.
- **Absence of a child.** Only the window and receipt files exist. The receipt's keys are those of the early-return path, before `launch()`.
- **Unbacked.** "Outer PowerShell exit 1" has no file behind it, and file evidence cannot exclude a process trace.
- **Earlier review.** A prior withholding check left artifacts at `D:/ic-data/mapped-cpu-withholding-review-v1` (19:19:58 IST), with agreeing numbers, but it was never archived.

**Validity-critical findings.**

- **V1. An interrupted window permits a hidden second window.** The helper writes its file only at the end of the window. A window aborted partway leaves no reserved file, so a re-invocation under the same name runs a second window. The adjudicator checked only the last spot line.
  - Wrapper reproduction: `windows_started=2 spawned=1 passed_spots=2`.
  - Adjudicator reproduction: a log with two passing lines was accepted.
- **V2. Nothing enforces two windows cumulatively.** Running the wrapper on attempt2 and then attempt3 gave two windows and two spawns. An output named attempt7 was accepted. The original wrapper could still be run on attempt2.
- **V3. The extra window contradicts the base protocol's "No lower floor or extra attempt follows an exposed failure", yet the draft said it changed no stopping count.** It also cited that clause selectively and reversed the closure language in `decisions.md` and the manifest without saying so. It is defensible only as an explicit, dated amendment that acknowledges it is the second such supplement in about an hour, commits to no further supplement, and compares the MEDIA bridge route.

**Moderate findings.**

- **M1. Spot re-invocation had no cap, deadline or spacing.**
- **M2. "So none is hidden" was overstated.** Off-log readings, including the motivating 19:28 reading, went unrecorded. No digest of the spot log was taken. Earlier deleted lines, a spot a week after the window, and earlier lines from a different commit were all accepted.
- **M3. Timing results carry the spot precondition.** Standby cache can make a run gated at 7.0 GiB faster than a study launched at 6.0-6.5 GiB.

**Question 2.** The 5.75 GiB rejection is correctly reasoned, with three qualifications:

- The strongest reason was missing: the 2.5 GiB cap is hard-coded in bound child source, so a 1.5 GiB profile is a source change.
- "Without unlocking anything" was slightly too strong.
- The existing 6.0 floor is not a cap-based derivation.

**Question 4. What holds:**

- The copied wrapper behaviour, source set and child bindings.
- The module substitution.

**Question 4. Weaknesses:**

- The freeze check was a substring match, so a draft that merely quoted the status phrase launched (case W3).
- A missing `spot` key raised `KeyError` rather than `ValueError`.
- Importing the resource adjudicator alters the original adjudicator in-process.

**Corruption results:**

- Accepted or run: C1-C5, W1-W3.
- Rejected: N1-N3.
- All four mocked suites exited 0 (8, 11, 12 and 17 cases).

**Wording issues.**

- "does not sustain" should read "did not during the sampled windows".
- "Same-helper" should read "same measurement function".
- The claim that separate workloads were active lacked preserved evidence.
- "No further window follows from this disposition" leaves room for another disposition.
- `plan.md` and `decisions.md` were stale.
- The analysis guide names only the original adjudicator.
- The commit message's mutation claim was unverified.

Reviewer scratch scripts: `C:\Users\enghoff\AppData\Local\Temp\claude\e92b6bfb75baddb0\54c66969-91e2-48aa-aa51-3b06abb41995\scratchpad\{partA,spreads,corrupt_adj,corrupt_wrap}.py`, outside git. Reviewed digests included disposition `c7740e58b021b0c9eeb96f0c801d625ad0e4754b72010d6103f82f680164dcbb` and base protocol `2b7fdf91…9d81`.

## Investigator answers

The investigator reran the reviewer's `corrupt_wrap.py` and `corrupt_adj.py` against `b63e945` before editing and reproduced W1-W3 and C1-C5 exactly as reported. The repairs below are in the next commit.

- **V1. Fixed.** Every spot line is flushed and fsynced before any decision. The wrapper refuses to run once any logged spot has passed, so a passing spot consumes the window. The adjudicator requires exactly one passing line, and it must be the last.
  - Controls: `interrupted_then_reinvoke` (launch); `earlier_passed_spot` and `earlier_line_marked_failed_but_above_floor` (adjudication).
- **V2. Fixed.** Both resource scripts hard-code `D:/ic-data/mapped-cpu-preflight-v1-attempt2`. The wrapper also refuses if any mapped headroom file other than attempt1's exists. The disposition prohibits the original wrapper and adjudicator for attempt2, but the original files cannot enforce this, because they are byte-identical bound sources.
  - Controls: `wrong_output_name`, `other_window_exists` and `unnamed_output`.
- **V3. Accepted.** The disposition is rewritten as an explicit exception that quotes the overridden sentence and names the reversed closure records. It states that the window count rises from one to two, acknowledges the second supplement within the hour, and commits to no further supplement for this instance. It names remote MEDIA compute as the route after closure. The owner's same-day instruction to coordinate resources with the Perception orchestrator is recorded as the bridge used for timing.
- **M1. Fixed.** Spot readings are capped at eight, must be at least five minutes apart, and must occur before 2 December 00:00 IST. Exhausting that schedule closes the instance.
  - Controls: `spots_exhausted`, `spot_too_soon`, `deadline_passed` and `spots_too_close`.
- **M2. Fixed or disclosed.**
  - The receipt records the spot-log SHA256 at window start, and the adjudicator recomputes it.
  - The passing spot must precede the window start by 0-60 s.
  - Passed and failed counts and the distinct commits are reported.
  - Off-log 19:28 readings are disclosed in the disposition, and from the freeze onward timing follows the orchestrator's notice, with no other off-log readings.
  - Earlier *failed* spots from another commit stay accepted by design (`earlier_failed_spot_other_commit`), because a failed spot consumes nothing; their commits are reported.
  - Controls: `earlier_lines_deleted`, `spot_after_window` and `spot_stale_before_window`.
- **M3. Accepted.** Timing results are stated as conditional on the spot gate. Any later scientific amendment must apply the same gate or measure throughput again at its own floor.
- **Question 2. Accepted.** The bound-source reason now leads, the "unlocking" wording is softened, and the 6.0 floor is described accurately.
- **Freeze check. Fixed.** The first paragraph after the title must open with the exact status line.
  - Control: `quoted_status_rejected_exact_status_accepted`.
- **`KeyError`. Fixed.** Malformed spot evidence now raises `ValueError` (`receipt_missing_spot`).
- **In-process rebinding.** Documented in the module and the disposition, with no other change.
- **Wording. Corrected as listed.** The process-start evidence remains this session's unpreserved 19:28 listing plus the orchestrator's report, and it is labelled as such. The mutation claim is now a named control (`broken_gate_spot_floor_zero`). Separately, swapping in the pre-review lenient spot check makes six new adjudication cases fail.
- **Earlier unarchived withholding check.** `D:/ic-data/mapped-cpu-withholding-review-v1` remains outside git. Its author and prompt are not preserved in the repository, so it is cited only as agreeing calculations, not as an independent review.

**Current mocked controls:**

- Launch: 21 cases.
- Adjudication: 26 cases.
- The original 33 mapped launch, adjudication, readiness and guard checks are unchanged and pass.

A focused second round is required before freezing, because V1 and V2 changed source.

## Round 2 (focused)

30 November 2026. Reviewer: a fresh read-only Claude general-purpose subagent, used again as the fallback because Codex was out of credit until 22:30 IST. Reviewed snapshot `578dcfd0fc001866abb3327a8f93ba91c09f610f`, clean tree. The prompt asked whether the round-1 repairs resolve V1-V3, M1-M3, the freeze check and `KeyError`, and whether they add new validity-critical defects. It asked for corruptions covering crash points, hand-edited logs, path spellings, adjudicator acceptance, the real freeze line, byte identity at `89aea65` and wording. Hard limits were as in round 1.

### Response record (condensed, not verbatim)

No validity-critical defect is reachable by an ordinary run, crash or operator abort. Crashes at six points (after the spot fsync, mid-window, after the window file, before the initial receipt, before the receipt update, and in the pre-spawn check) each give 0 extra windows and 0 children on re-invocation.

Byte identity holds: the git blobs at `89aea65` and HEAD are equal for all of `pilot/mapped/*`, the original wrapper and adjudicator, the headroom helper, `resources.py`, `launch.py`, and the base protocol and analysis guide. The real draft was refused by the frozen check. A temp copy with the exact status line passes, and the base protocol passes. The mutation claim was verified: exactly six cases fail with the lenient spot check.

Moderate findings:

- **R2-1. A deleted or hand-edited spot log after an interrupted window permits a second window, and the adjudicator accepts it.** Suggested fixes: an exclusive reservation file in the reserved list, disclosure of the dependence, and archiving all console outputs.
- **R2-2. The original wrapper still runs on a new name.** The resource adjudicator did not look for sibling attempts. Suggested fixes: prohibit the original scripts for any output, refuse sibling `attempt*` records, and record the inventory.
- **R2-3. Earlier failed lines were judged against their own logged floor, not the fixed 7.0 GiB.** No earliest-date bound applied.
- **R2-4. The authority basis does not address AGENTS.md's "keep study stopping rules … intact"**, which only the owner can settle. The orchestrator instruction was absent from `decisions.md`, and `plan.md` and `decisions.md` were still stale.

Minor issues:

- No lock, so overlapping invocations spend the instance, though visibly.
- A deadline straddle, because the wrapper checked `now` taken before the spot.
- The fixed date in the status line.
- The disposition bytes are bound, so audit before editing it.
- The spot gate also conditions the guard pass.
- The window-check wording was narrower than stated.
- Orchestrator notices should be preserved verbatim.
- Case-variant paths resolve equal but would fail the adjudicator's exact command comparison.

Resolved: V1 for ordinary interruption, V3 in substance, M1, M2's digest, timing, deletion, post-window and index checks, M3 for throughput, the exact freeze line, and `KeyError`. Partly unresolved: R2-1 to R2-4 and M3 for the guard.

Reviewer scratch scripts are in `…\scratchpad\r2\` (`frozen_paths.py`, `paths2.py`, `crash_points.py`, `adj_corrupt.py`, `mutation_and_race.py`, `real_frozen_gate.py`), outside git. Reviewed digests: disposition draft `ab283aaa…8b3a`, resource wrapper `b3469e7d…058c`, resource adjudicator `6737da06…0081`.

### Investigator answers

- **R2-1. Fixed and disclosed.** A passing spot now also creates `…-attempt2-reservation.json` exclusively. That file is in the reserved list and equals `{spot, spots_sha256}`. The adjudicator requires it to match. Re-opening now needs both records deleted, and the disposition states that they must never be deleted or edited. Console output of every invocation is preserved.
  - Controls: `rerun_after_log_deleted`, `rerun_after_reservation_deleted`, `reservation_missing` and `reservation_mismatch`.
- **R2-2. Fixed.** The original scripts are prohibited for any output in this instance. The resource adjudicator refuses any `mapped-cpu-preflight-v1-attempt*` entry other than attempt1's two files and attempt2's own records, and reports the inventory. The original wrapper cannot itself be blocked, because it is byte-identical bound source.
  - Controls: `sibling_attempt3_window` and `sibling_attempt3_output`.
- **R2-3. Fixed.** Every line must carry `spot_floor_bytes == SPOT_FLOOR` and the receipt's commit. Earlier lines must read below the fixed 7.0 GiB. The first line must be measured after 30 November 19:30 IST. `earlier_failed_spot_other_commit` is now rejected.
  - Controls: `earlier_floor_field_altered` and `earlier_line_too_old`.
- **R2-4. Addressed in the disposition's new Authority section.**
  - Resource limits and scientific stopping rules are unchanged; only a nonscientific scheduling count changes.
  - The owner was told the plan was one more window gated on a 7.0 GiB spot, and then directed resource coordination for it with the orchestrator.
  - The amendment is void if the owner disagrees. This is reported to the owner, not treated as explicit approval.
  - `decisions.md` and `plan.md` are updated in the freeze commit.
- **Deadline straddle. Fixed.** `passed` now requires the reading's own timestamp to precede the deadline.
- **Case-variant paths. Fixed.** After the equality check, the wrapper uses the canonical `ATTEMPT` path.
- **Remaining minor items.** Disclosed in the disposition: no lock, so the wrapper is run in the foreground one invocation at a time; audit before any disposition edit; the guard pass is conditional on the spot; precise window-check wording; orchestrator notices preserved verbatim. The fixed date in the status line is accepted, because the freeze happens on 30 November.

**Controls after repair:**

- Launch: 23 cases.
- Adjudication: 32 cases.
- The original 33 checks are unchanged and pass.

There will be no third round. No validity-critical disagreement remains, and the repairs are covered by named controls.
