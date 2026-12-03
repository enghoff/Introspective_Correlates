# Review: sprint Phase 2 addendum v2

Focused pre-freeze review of [sprint-phase2-v2.md](../sprint-phase2-v2.md) and its code change, by Codex CLI (the project's default reviewer). The amended addendum v1 has its own [review record](sprint-phase2-v1.md).

## Round 1 (4 December 2026): prompt

````text
You are an independent reviewer for a research repository at d:/introspective-correlates (read AGENTS.md first). Do not modify any tracked file; write nothing except your answer.

Review, before freeze, the sprint Phase 2 addendum v2, an amendment to the Phase 2 addendum v1 that you reviewed in four rounds (record: docs/reviews/sprint-phase2-v1.md) and that was frozen at revision 4 (commit 09674e2).

Context: attempt 1 under v1 ran validly and stopped at the eligibility screen (`screen_too_few_exploration_families`: 3 of 16 open development families eligible, 4 needed). No history was run on any material. Read:
- docs/results/sprint-phase2-v1/README.md (attempt 1's result) and docs/results/sprint-phase2-v1/attempt1/ (its small outputs, including session/screen-decision.json)
- docs/decisions.md (the last three entries: freeze, attempt 1 compute and disposition, the investigator's reassessment)
- docs/sprint-phase2-v2.md (the amendment under review, draft revision 1, commit 8b62a23)
- `git diff 09674e2 8b62a23 -- pilot` (the whole code change), and pilot/sprint/phase2/compare_screens.py

Questions:
1. Is moving the two eligible reserve words (sling, dummy) into exploration, with every criterion, the gate and the bar unchanged, a sound and adequately justified amendment after a screen stop? Does it, or anything else in v2, let validation outcomes or validation-family information beyond the clean screen reach configuration selection? Is the investigator's information state (attempt 1's screen seen in full for open families, in aggregate for the pool) adequately disclosed, and does it create a bias the amendment does not address?
2. Does the code implement exactly the stated allocation (rules.eligibility, phase2.families_for and its callers, adjudicate.py), with no other behavioural change? Could a word appear in both exploration and validation, could the calibration lookup or the audit's family binding break for pool words in exploration, and does the adjudicator still adjudicate v1's attempt correctly only from a checkout of 09674e2?
3. Is the pre-registered screen comparison (compare_screens.py) fit for purpose, and is "the rerun's decisions govern; differences reported" the right policy if the rerun's eligibility differs from attempt 1's?
4. Anything else that must change before freeze.

The investigator reports 98 Phase 2 checks and 27 harness checks passing (D:/ic-data/venv-olmo3/Scripts/python.exe; Python may be unavailable in your sandbox; say whether you could run anything).

Output: findings ranked by severity (high / moderate / low), each with the file and line or section, the concrete failure, and the repair you recommend. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
````

## Round 1 (20:52-20:54Z on 3 December 2026; 4 December local time): output, verbatim

`codex exec` on draft revision 1 (8b62a23), exit code 0. Verdict: ready to freeze after repairs.

````text
The amendment is sound in principle: it changes allocation after a material shortage, without using history outcomes or lowering criteria. The information disclosure in v2 is adequate, including knowledge of eligible pool words, variants and unresolved kinds. This remains an adaptive development amendment; validation supports generalization within the screened material population.

Two repairs are needed before freeze.

1. **High — Fault retries can move previously explored pool families into validation.**  
   **Files:** [sprint-phase2-v2.md](/D:/introspective-correlates/docs/sprint-phase2-v2.md:17), “The session”; inherited [v1 software-fault rule](/D:/introspective-correlates/docs/sprint-phase2-v1.md:185); `rules.eligibility`.

   Within one attempt, the allocation is disjoint. Across fault retries, it need not remain so. Suppose v2 explores sling, then faults. If an earlier validation word becomes ineligible on the retry’s screen, sling can move into the first six and become validation material despite its previous exploration. Conversely, a previously scored validation family could move into exploration. Neither the allocation code nor adjudicator checks earlier attempts.

   **Repair:** Preserve family roles once any history is run. Explicitly prohibit cross-role migration on retries, with a launch/audit guard against prior-attempt exposure. If recomputed allocation would cross that boundary, stop and reassess rather than treating the difference as merely descriptive. Add a synthetic fault-retry check reproducing this case.

   “The rerun’s decisions govern; differences reported” is appropriate for the immediate rerun of attempt 1, because attempt 1 ran no histories. It needs this qualification for subsequent retries.

2. **Low — The comparison detects some changes without reporting what changed.**  
   **File:** [compare_screens.py](/D:/introspective-correlates/pilot/sprint/phase2/compare_screens.py:82), particularly lines 96–101.

   A weak-to-conflicting change can enter `families_differing` while the emitted chosen variants and eligibility flags remain identical: the old/new unresolved kinds are omitted. Sense changes are reported only as a total, without identifying their readings.

   **Repair:** Emit each changed reading’s row key, result path and old/new sense, plus old/new unresolved kinds by variant. Add a fixture where only unresolved kind changes while eligibility and chosen variant remain unchanged. This completes the promised descriptive comparison without introducing a repeatability acceptance threshold.

Otherwise, source inspection supports the implementation:

- Exploration receives eligible development words plus eligible pool words after the first six; validation receives the first six. The committed material has unique words, and `families_for` asserts uniqueness across groups.
- Pool exploration words receive calibration from their original `validation_pool` records. The audit hashes the same expanded family objects used by the runner, so their family binding remains consistent.
- Selection indexes histories and calibration only for exploration words. I found no within-attempt path from validation intervention outcomes into configuration selection.
- The whole `pilot` diff preserves the scientific criteria, configurations, scoring, gate and validation bar; the other changes support allocation, comparison and checks.
- Historical adjudication correctly requires the v1 frozen sources. Running the v2 adjudicator with `--frozen 09674e2` should reject the source mismatch; it should not reinterpret attempt 1 using v2 allocation.

I could run Git and PowerShell inspection, but Python failed before executing code: the specified venv could not reach its Microsoft Store base interpreter. I therefore could not independently confirm the reported 98 Phase 2 or 27 harness checks. I wrote no files.

ready to freeze after repairs
````

## Investigator's answers to round 1 (4 December 2026)

Both findings were accepted and repaired in revision 2. `check_phase2.py` now passes 104 checks and `check_harness.py` 27. Codex again could not run Python.

1. **Fault retries could move explored pool families into validation (high). Repaired.** A roles lock now guards retries.
   - If a faulted attempt ran any history, the fault-repair commit adds `pilot/sprint/phase2/roles-lock.json` with that attempt's exploration and validation allocation, words and chosen variants.
   - `phase2.py` reads the lock. `rules.roles_ok` requires the recomputed allocation to equal it exactly. A difference stops the session after the screen with the disposition `roles_changed_on_retry`, which leads to a reassessment.
   - The adjudicator reads the lock at the frozen commit, requires the session to have applied exactly it, recomputes the roles check and enforces the stages it implies.

   New checks run in the temporary clone with lock commits. They cover a retry keeping the locked roles (proceeds and passes), a retry whose roles would change (stops after the screen, valid, no exploration ledger) and a session that ignored the lock (invalid). The addendum states that "the rerun's decisions govern" applies to the move from attempt 1, which ran no history, and that later retries are governed by the lock.
2. **The comparison did not report what changed (low). Repaired.** `compare_screens.py` now lists each reading that changes sense, with its row key, result path and both senses. It also gives both unresolved kinds per variant for every differing family. A new fixture changes only one variant's unresolved kind, weak to conflicting, without changing eligibility or the chosen variant, and the report shows exactly that.

## Round 2 (20:59-21:00Z on 3 December 2026; 4 December local time): narrow check of revision 2

`codex exec` on revision 2 (6d282bd), exit code 0. Verdict: ready to freeze after repairs.

### Prompt

````text
You are an independent reviewer for a research repository at d:/introspective-correlates (read AGENTS.md first). Do not modify any tracked file; write nothing except your answer.

Round 2: a narrow check, before freeze, of the repairs to your round 1 findings on the sprint Phase 2 addendum v2. Your round 1 output and the investigator's answers are in docs/reviews/sprint-phase2-v2.md. Revision 1 was 8b62a23; revision 2 is 6d282bd. `git diff 8b62a23 6d282bd` shows the whole change.

Questions:
1. Is each round 1 finding repaired (the roles lock across fault retries; the comparison's report of what changed)?
2. Does the change introduce a fault: could the roles lock stop or invalidate a valid first v2 attempt (no lock file exists at the frozen commit), could a session ignore or misapply a lock without the adjudicator noticing, is the disposition order (invalid, then roles_changed_on_retry, then the v1 dispositions) right, and do the clone-based lock checks test what they claim?

Keep to defects in this change. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
````

### Output, verbatim

````text
Both round 1 findings are repaired in the production implementation at **6d282bd**. One low-severity test repair remains.

**Low — The migration fixture uses an impossible prior allocation.** In [check_phase2.py:629](/D:/introspective-correlates/pilot/sprint/phase2/check_phase2.py:629), `moved` adds `pool_explored` to validation while retaining it in exploration. No valid screen can produce that overlapping allocation. The check demonstrates rejection of an unequal lock, but does not reproduce cross-role migration between valid attempts.

**Repair:** Lock a valid earlier screen allocation, then make an earlier validation word ineligible in the retry ledger so a previously explored pool word enters validation. Verify the screen-only stop and rejection when the session ignores that lock.

Otherwise, source inspection supports the repairs:

- With no lock, `roles_ok` returns true; the first valid v2 attempt can proceed.
- The adjudicator reads the lock from the specified frozen commit, compares the session’s recorded lock, recomputes compliance, and checks the resulting stages. Ignoring or misapplying it is detected.
- Disposition precedence is correct: `invalid`, then `roles_changed_on_retry`, then inherited dispositions.
- The clone checks correctly exercise commit-specific lock retrieval, including adjudicating the earlier lock commit while the checkout contains the later lock.
- The comparison now reports changed readings by row/path with both senses, and old/new unresolved kinds.

I could inspect Git and source files, but Python failed before execution because the venv’s base interpreter was unavailable. I wrote no files.

ready to freeze after repairs
````

## Investigator's answer to round 2 (4 December 2026)

1. **The migration fixture used an impossible prior allocation (low). Repaired; the change is to the tests only.** The check now reproduces the case the lock exists for:
   - the lock is a valid earlier allocation, with one pool word in exploration;
   - in the retry's screen the first validation word turns ineligible, so the retry's own decision moves the explored pool word into validation. The check asserts that move;
   - the retry stops after the screen (`roles_changed_on_retry`, valid, no exploration ledger);
   - the same retry with the lock ignored is invalid.

   No production code changed. There are still 104 checks, all passing.

## Round 3 (21:03-21:04Z on 3 December 2026; 4 December local time): narrow check of the fixture repair

`codex exec` on 22a5454, exit code 0. Verdict: ready to freeze.

### Prompt

````text
You are an independent reviewer for a research repository at d:/introspective-correlates (read AGENTS.md first). Do not modify any tracked file; write nothing except your answer.

Round 3: a narrow check, before freeze, of the single repair to your round 2 finding on the sprint Phase 2 addendum v2 (the roles-lock migration fixture used an impossible prior allocation). Your round 2 output and the investigator's answer are in docs/reviews/sprint-phase2-v2.md. Revision 2 was 6d282bd; the repair is commit 22a5454 (tests only). `git diff 6d282bd 22a5454` shows the whole change.

Question: is the round 2 finding repaired, and does the change introduce any defect? Keep to this change. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
````

### Output, verbatim

````text
The round 2 finding is repaired at **22a5454**. The fixture now locks a valid, disjoint prior allocation, makes an earlier validation word ineligible, and explicitly checks that the previously explored pool word moves into validation. It verifies both the screen-only stop when applying the lock and invalidation when ignoring it.

I found no defect introduced by this change. Verification was by source inspection; the pinned Python interpreter could not start because its base executable was unavailable. I wrote no files.

ready to freeze
````

## Disposition

Addendum v2 is frozen at revision 2 (4 December 2026), with code and checks as of 22a5454. Codex inspected the source in all three rounds and could not run Python. The 104 Phase 2 checks and 27 harness checks were run by the investigator only, a recorded limitation. Every limitation carried by v1 still applies. In addition, two of the five expected exploration families come from the pool, which was written by the same investigator on the same day as the validation words.
