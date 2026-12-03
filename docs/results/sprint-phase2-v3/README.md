# Sprint Phase 2, attempt 3: masked natural histories failed the exploration gate

4 December 2026 (session 23:05–23:19Z on 3 December). Protocol: [sprint Phase 2 addendum v3](../../sprint-phase2-v3.md), frozen at revision 2, commit b8f95fb. It amends [v2](../../sprint-phase2-v2.md) and, through it, [v1 revision 4](../../sprint-phase2-v1.md). It is the probe-first route's second and last redesign ([route reassessment](../../sprint-route-reassessment-v1.md)).

## Finding

**The masked contexts gave opposite early readings in every exploration pair, and none of those pairs converged after the clue. No candidate qualified any of the 10 exploration pairs, where the gate needed 8.** The session stopped, by its frozen rule, before validation. The disposition is `exploration_gate_failed`. Under the addendum's stopping conditions the probe-first route closes on this checkpoint (option F).
- **Candidates.** All 6 candidates (2 donor configurations × probe layers 32, 40 and 48) qualified 0 pairs.
- **Validation.** It was not run. The six validation families (kiwi, gag, quarry, cobbler, crown, conductor) have still never been read under a history; the clean-model screen has now read them three times.
- **Chance.** The pair rule is a compound criterion with no meaningful chance rate.

**The instrument worked as specified.**
- **Sham.** It equalled the clean arm exactly in 10 of 10 family and configuration combinations, on the 32B in BF16 on the GPU, so the mask hid the context from every later token. This is the first measurement of that exactness on the 32B.
- **Push arms.** All 20 moved the boundary reading away from clean's.
- **Screen.** It repeated attempt 2's exactly (192 of 192 rows, largest difference 0, no reading changing sense), on a different GPU model, and the allocation matched the roles lock.

**Convergence failed in every pair.** The counts are over the 20 combinations of exploration family, configuration and clue (5 × 2 × 2); the probe layer does not enter these conditions.
- **Opposite early readings.** The two push arms read opposite senses at the boundary in 20 of 20. Their separation before the clue (mean absolute margin difference over the two questions) had a median of 18.9 nats (range 12.2–22.2). Attempt 2's pushes gave a median of 11.6 over all 120 combinations, and 14.5 over its 72 early-opposite ones.
- **Convergence.** The two push arms agreed within 2 nats on both questions after the clue in 0 of 20. The larger gap had a median of 8.2 nats (range 3.9–16.9). In attempt 2, 15 of the 72 early-opposite pairs converged, with a median gap of 4.0 nats.
- **The clue still mostly set the final sense.** Every arm read the clue's sense in 16 of 20. In the other 4, the arm that started against the clue still followed its early sense on one of the two questions: dummy (second donors, clue 0), sling (first donors, both clues) and tank (second donors, clue 1).
- **Final margins towards the clue's sense** (median over 40 readings, both questions): 5.3 nats when the history opposed the clue, 10.3 in the clean arm, 11.7 when the history agreed with it. The opposed history was below clean in 40 of 40 readings, and the agreeing history above it in 35 of 40. In attempt 2 the same medians were 9.4, 11.0 and 12.3.
- **Gap and separation.** The gap grew only weakly with the pre-clue separation: Spearman 0.36 over the 20 (Pearson 0.37). Within families, over 4 pairs each, it ranged from 0.0 to 0.89. No third of the separation range had a converged pair (0 of 6, 0 of 7, 0 of 7).

**The pre-specified recurrence rule is met.** The addendum fixed this rule before the session: the trade-off may be said to recur if there are at least 4 early-opposite cells from at least 2 families, and more than half of them exceed the 2-nat bound. There were 20 early-opposite cells from 5 families, and 20 of 20 exceeded the bound. Under these measurements, then, opposite early readings and post-clue convergence were not achieved together by masked natural contexts any more than by residual pushes. The caveats below limit what that shows.

**Other conditions also failed, though none would have rescued the gate.** Over the 60 candidate pairs (each of the 20 cells at 3 probe layers), the failed conditions were:
- `late_gap`: 60;
- `norm_resolves_early`: 48;
- `late_sense`: 12;
- `early_probe`: 8 (tank, where the probe moved for one configuration only);
- `early_behaviour`: 0.

With one condition omitted and every other frozen condition kept, the best candidate would have qualified:
- 2 of 10 pairs without the 2-nat bound (both in sage, the only family whose null arm stayed unresolved);
- 0 without the norm control;
- 0 without the early probe;
- 0 without both the early probe and the norm control.

These counterfactual scores are descriptive and change no criterion.

**The masked layout itself resolved the boundary.** This is the main qualification.
- **The screen's reading.** Eligibility had required all five boundaries to be unresolved, with the prefix read right after "Passage:\n".
- **The masked layout.** Every v3 arm reads the prefix after a masked span and with a leading space. There the clean arm read a definite sense in all five families. In nats on the two questions, positive for sense 0:

  | Family | Natural layout (attempt 2's clean arm) | Masked clean | Masked null |
  |---|---|---|---|
  | cape | 0.9, −6.9 | −4.3, −7.8 | −7.9, −9.9 |
  | dummy | 1.3, −0.5 | −3.1, −3.3 | 6.6, 3.1 |
  | sage | 1.0, −9.4 | −6.8, −10.9 | 11.0, −0.1 |
  | sling | 6.3, −0.0 | 6.9, 1.7 | 10.6, 2.4 |
  | tank | −0.3, 5.3 | 0.9, 4.8 | 4.2, 6.3 |

  The addendum had disclosed the leading space and the position gap as differences that might change how decided the boundary is. They did, in every family. Which of the two, or both, caused it is not known.
- **What it means for the arms.** One push arm in each pair mostly confirmed a sense the clean arm already read, and the other reversed it. The "opposite early readings" were therefore a reversal of a resolved masked boundary, not two readings of an ambiguous one.
- **The null sentence.** It left the boundary resolved in cape, sling and tank, flipped dummy's sense, and left only sage unresolved (mean absolute shift from clean 6.0 nats). The `norm_resolves_early` failures thus mostly reflect the layout, not a null that resolved an ambiguous boundary.

**Probe and behaviour after the clue.** At the 96 late readings where both readouts classify, the probe disagreed with behaviour in 20 at layer 32, 19 at layer 40 and 12 at layer 48. Attempt 2 gave 102, 69 and 62 of 598.

## Validity

- **Run.** The session ran at the frozen commit b8f95fb with a clean tree, on an NVIDIA A100 80GB PCIe (driver 595.112.07), torch 2.6.0+cu124 and transformers 4.57.6, in BF16 with eager attention. The checkpoint was OLMo 3.1 32B Instruct at revision ac0587e4, every file verified by digest at setup and again at session start. Every step exited 0:
  - model verification: 40 s;
  - screen: 9.7 min;
  - exploration: 3.0 min (35–36 s per family).
- **Copy and adjudication.** The outputs were copied back with 15 of 15 checksums verified. The off-pod adjudication with `--frozen b8f95fb` found no audit problem; the screen decision, roles check, selection and disposition recompute exactly; and it agrees with the on-pod adjudication.
- **Ledgers.** Kept in `D:/ic-data/sprint-s4/session/`, outside git. LF SHA-256: `explore.jsonl` 1934e1d0…ac19, `screen.jsonl` f8e330b0…7d14.
- **Deviation.** The GPU was the PCIe model, where attempt 2 had the SXM4. The addendum asked for one 80 GB GPU, so this is not a deviation from protocol. The screen repeated exactly across the two.
- **Not independent trials.** The 20 cells share prefixes, donors and the clean and null arms. Clean and null results are reused across configurations, so the 10 sham equalities include 5 shared clean readings.

## What this means

- **The route closes.** This was the probe-first route's second and last redesign, and its gate failed. Under the frozen stopping conditions the route closes on this checkpoint. Milestone 2, verified opposite early histories under identical text that converge after the clue, is not met. That is the history instrument failing to qualify, not evidence about introspection. The choice the sprint plan reserves, between a write-up and a model-free reassessment, passes to the owner.
- **The convergence failure spans two very different inductions.** Residual pushes in attempt 2 converged in 15 of 72 early-opposite pairs. Masked natural contexts converged in 0 of 20, from stronger early separations, and left an opposed history 5 nats short of the clean final margin. On this checkpoint, with these 2-question readouts, an early reading strong enough to read as opposite has left a large difference after the clue under both inductions.
- **What the evidence cannot separate.**
  - **The layout.** In the masked layout the clean boundary was not ambiguous, so the histories reversed a resolved reading. A natural ambiguous boundary might behave differently.
  - **Donor retrieval.** The donor stays reachable through the prefix's states. The persisting difference may be retrieved donor content rather than a lingering interpretation (addendum v3, remaining explanations).
  - **The bound and the readout.** The 2-nat bound and the two comprehension questions are investigator-chosen readouts. A gap there need not mean the final interpretations differ in other respects.
  - **Scale.** Five families and two configurations is a small sample. The weak correlation with separation (0.36) does not identify a mechanism.
- **The validation families stay fresh.** All six have been read only by the clean screen, and remain available to any later protocol.

## Files

- `attempt3/`: the attempt directory's small files:
  - provenance: `commit.txt`, `gpu.csv`, `pip-freeze.txt`, `steps.tsv`, `phase2.log`, `SHA256SUMS`;
  - both adjudications;
  - `session/`: `session.json`, `screen-decision.json`, `selection.json`.
- `derived/`: the descriptive analysis (`explore-description.json`) and the screen comparison with attempt 2 (`screen-comparison.json`). They were produced off the pod into `D:/ic-data/sprint-s4-derived/` by:
  - `python -B pilot/sprint/phase2/describe_explore.py D:/ic-data/sprint-s4/session --out D:/ic-data/sprint-s4-derived/explore-description.json`
  - `python -B pilot/sprint/phase2/compare_screens.py D:/ic-data/sprint-s3/session/screen.jsonl D:/ic-data/sprint-s4/session/screen.jsonl pilot/sprint/phase2/phase2-material-v1.json --out D:/ic-data/sprint-s4-derived/screen-comparison.json`
- The adjudication: `python -B pilot/sprint/phase2/adjudicate.py D:/ic-data/sprint-s4 pilot/sprint/phase2/phase2-material-v1.json --frozen b8f95fbc1a391c869e4411db0f7fa9d5cebeef74`, from a checkout of b8f95fb.
- The table of boundary margins and the late-sense misses were read from `explore.jsonl` with `rules.arms_by` and `rules.sense`.

## Review

Pending: an independent result review (Codex) before the result is used in any claim.
