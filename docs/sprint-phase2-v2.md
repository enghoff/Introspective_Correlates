# Sprint Phase 2 addendum v2: exploration enlarged by the unused eligible pool words

4 December 2026. **Status: frozen at revision 2 (4 December 2026)**, after three Codex rounds ([review record](reviews/sprint-phase2-v2.md)). Code and checks are those of 22a5454. The freeze is the commit that records this status; the session runs at it, and the adjudicator is given it with `--frozen`. No history has been run on any Phase 2 material. This addendum amends the [Phase 2 addendum v1](sprint-phase2-v1.md), frozen at revision 4 (09674e2), after [attempt 1](results/sprint-phase2-v1/README.md) stopped at the eligibility screen. Everything in v1 revision 4 holds unless this document changes it.

## Why

Attempt 1 ran validly and stopped by its frozen rule (`screen_too_few_exploration_families`). Only 3 of the 16 open development families were eligible (cape, sage, tank), where exploration needs at least 4.
- **No test.** No history was run, so the route's question, whether a configuration selected on open families validates on fresh ones, has not been tested.
- **Pool.** Of the 32 fresh pool words, 8 were eligible. Six were assigned to validation and two (sling, dummy) to the reserve.
- **The reserve cannot do its job.** v1 kept it for a later selection, but a later selection needs six fresh validation families and only two remain. They cannot serve that purpose.

The reassessment ([decisions](decisions.md), 4 December) chose the smallest change that lets the frozen design test its question: eligible pool words after the first six join exploration. It relaxes no criterion and uses no history outcome. Authoring more open words was the alternative. It was not chosen because, at the observed eligible rate of about 20%, it needs about 20 new words for every 4 eligible, and it delays the test without changing it.

## The change

- **Allocation.** Exploration is the eligible development families together with the eligible pool words after the first six in the fixed validation order. Validation is still the first six eligible pool words in that order. There is no reserve. Each exploration word's group is recorded (`exploration_groups`).
- **Everything else is unchanged.** That covers eligibility E1–E5, the variant choice, the 12 configurations and 3 probe layers, the pair rule and its controls, the selection and its tie-breaks, the gate (⌈0.75 × 2n⌉ of the 2n exploration pairs, with at least 4 exploration families), the validation bar (at least 10 of 12 pairs, with one in every family), the dispositions, the execution audit and the fault rule. The material is unchanged (`phase2-material-v1.json`, LF SHA-256 `4ef258ae…`).
- **After `validation_failed`.** A new selection now needs newly authored fresh words, because no reserve remains.
- **Roles are kept across fault retries.** v1's fault rule reruns a faulted session from the start, which recomputes the allocation. Without a guard, a retry could move a family across roles. A word explored before the fault could become validation material, or a validation family already scored could become exploration material.
  - If a faulted attempt ran any history, the fault-repair commit adds `pilot/sprint/phase2/roles-lock.json`. It records that attempt's exploration and validation allocation, words and chosen variants.
  - The retry recomputes the allocation from its own screen. If it differs from the lock in any way, the session stops after the screen with the new disposition `roles_changed_on_retry`, which leads to a reassessment instead of a history.
  - The adjudicator reads the lock at the frozen commit and requires the session to have applied exactly that lock.
  - If no history ran in the faulted attempt, no lock is written and the retry's allocation stands. That is the case for the move from attempt 1 to this session.

## The session

The v2 session reruns everything from the start, including the full clean-model screen, so the allocation is recomputed mechanically and the rerun's own decisions govern.

**Repeatability.** `compare_screens.py`, written before the session, compares the rerun's screen ledger with attempt 1's, row by row. It reports:
- exactly equal rows;
- the largest numerical difference;
- every reading that changes sense, by row and path, with both senses;
- every family whose eligibility, chosen variant or unresolved kind changes, with both values per variant;
- any change in the exploration or validation sets.

This is descriptive: a difference does not invalidate either attempt, and it is reported as a repeatability result. "The rerun's decisions govern" applies here because attempt 1 ran no history; later retries are governed by the roles lock above.

**Expected allocation.** If the screen repeats exactly, the v2 rules applied to attempt 1's ledger give:
- exploration: cape (A), sage (A), tank (B), and from the pool sling (A) and dummy (B). That is 5 families and 10 pairs, so the gate needs 8 of 10;
- validation: kiwi (A), gag (B), quarry (A), cobbler (B), crown (B) and conductor (A).

## What the investigator knows

The investigator has seen attempt 1's screen:
- for the open development families, in full;
- for the pool, the screen decision, read as aggregate failure counts per criterion and the eligible words with their chosen variants and unresolved kinds.

No intervention has been run on any Phase 2 family, and no per-family pool reading has been examined. Sling and dummy become open development material once they are explored.

## Scope and alternative explanations

As in v1, with one addition. Two of the five exploration families come from the pool, which was written by the same investigator on the same day as the validation words. This makes exploration more like validation. It is disclosed, not corrected; it does not let validation outcomes reach selection.

## Code and checks

- **Code.** `pilot/sprint/phase2/`:
  - `rules.eligibility` gives the v2 allocation;
  - `phase2.families_for` looks words up across both groups;
  - `compare_screens.py` is new.
- **Roles lock.** `rules.roles_ok` and the disposition `roles_changed_on_retry`; `phase2.load_roles_lock`; the adjudicator's lock check.
- **Checks.** `check_phase2.py` passes 104. They cover:
  - the v2 allocation, and a pool family explored and audited in a synthetic attempt;
  - the comparison on identical ledgers, on a changed reading and eligibility, and on a change of unresolved kind alone;
  - a retry that keeps the locked roles, a retry whose roles would change (stopped after the screen) and a session that ignored the lock (invalid).

  The 27 harness checks pass.
- **Adjudication.** An attempt under v1 is adjudicated from a checkout of 09674e2, as the freeze binding requires. The v2 attempt is adjudicated against v2's frozen commit.

## Compute

Attempt 1 measured 16 min for the session (44 s of model verification, then the screen) and about 5 min for setup.

| Step | Time |
|---|---|
| Setup and weights download | about 5–8 minutes |
| Model verification and screen | about 16 minutes |
| Exploration, 5 families × 12 configurations × 5 arms | about 10 minutes, from Phase 1's rate of 134–217 s per family for 24–28 configurations |
| Validation | about 1 minute |

That is about 35–40 minutes, about $1.50 at $2.19 per hour, with a 3-hour fuse. Sprint spend so far is about $6.57 of $40.

## Review

Codex reviewed v2 in three rounds:
- round 1: sound in principle, with two repairs. The roles lock across fault retries (high) and a detailed comparison report (low) went into revision 2;
- round 2: one low fixture repair, made in the tests only;
- round 3: "ready to freeze".

Codex inspected the source in every round. Its sandbox could not run Python; the investigator ran the checks.

The questions for round 1 were: The questions for it:
- is moving the reserve into exploration sound, and does anything let validation outcomes or validation-family information beyond the clean screen reach selection;
- is the code change exactly the stated allocation;
- is the repeatability comparison fit for purpose.

## Revisions

- 1 (4 December 2026): draft.
- 2 (4 December 2026): after Codex round 1: roles lock across fault retries (`roles_changed_on_retry`); the comparison reports each changed reading and unresolved kind (104 checks).
- Frozen (4 December 2026) at revision 2 after Codex round 3, with code and checks as of 22a5454.
