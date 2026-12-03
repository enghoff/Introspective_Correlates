# Sprint Phase 2, attempt 2: the exploration gate failed

4 December 2026 (session 21:13–21:41Z on 3 December). Protocol: [sprint Phase 2 addendum v2](../../sprint-phase2-v2.md), frozen at revision 2, commit c1f6edc. It amends [v1 revision 4](../../sprint-phase2-v1.md).

## Finding

**No configuration produced verified opposite-then-converging histories in more than 2 of the 10 exploration pairs, where the gate needed 8. The session therefore stopped, by its frozen rule, before validation.** The disposition is `exploration_gate_failed`.
- **Validation.** It was not run. The six validation families (kiwi, gag, quarry, cobbler, crown, conductor) remain fresh for history evaluation. They have been read only by the clean-model screen, twice, so they are not wholly unseen.
- **Best candidate.** The best of the 36 candidates (12 configurations × 3 probe layers) was an additive push at ×1.0 over layers 12–19, read by the probe at layer 32. It qualified 2 pairs, both in sage. 14 candidates qualified any pair, and none qualified more than 2.
- **Chance.** The pair rule is a compound criterion with no meaningful chance rate.

**Convergence after the clue was the largest bottleneck, though not the only one.** Pushes strong enough to give opposite readings before the clue left a difference after it that exceeded the 2-nat bound. This is an operational trade-off under these measurements; it does not identify the mechanism. The counts below are over the 120 combinations of family, configuration and clue; the probe layer does not enter these conditions.
- **The final sense.** The clue set it in 118 of 120 pairs, in both push arms and in the clean, sham and norm arms.
- **Opposite readings.** The two pushes gave opposite readings at the boundary in 72 of 120.
- **Convergence.** The two push arms agreed within the 2-nat bound on both comprehension questions after the clue in only 38 of 120. The median of the larger gap was 3.3 nats. Among the 72 pairs with opposite early readings, 15 converged, with a median gap of 4.0 nats.
- **The trace grows with the push.** The larger the pushes' separation before the clue (mean absolute margin difference between the two arms), the larger the gap after it. The Spearman correlation was 0.65 over the 120 pairs; the Pearson correlation was 0.58. Within each family over its 24 pairs, Spearman was 0.58 to 0.91 (tank 0.58, cape 0.76, sage 0.77, dummy 0.80, sling 0.91). Ties take average ranks; the first version of this record gave 0.62 to 0.90 from a tie-handling fault, and the pooled value is unchanged. Of each family's pairs with opposite early readings, the number that converged was:
  - cape: 2 of 14;
  - dummy: 1 of 18;
  - sage: 4 of 12;
  - sling: 8 of 22;
  - tank: 0 of 6.

| Pre-clue separation (nats), by third | Opposite early readings | Converged within 2 nats | Both |
|---|---|---|---|
| 4.4–9.9 (weakest) | 6/40 | 24/40 | 5/40 |
| 10.0–14.3 | 28/40 | 13/40 | 9/40 |
| 14.3–21.1 (strongest) | 38/40 | 1/40 | 1/40 |

**Other conditions failed in particular families.** Over all 360 candidate pairs, the failed conditions were:
- `late_gap`: 246;
- `early_behaviour`: 144;
- `early_probe`: 134;
- `norm_resolves_early`: 84;
- `late_sense`: 6.

A pair can fail several conditions at once; `late_gap` was the only failed condition in 97 of the 360. No single condition explains the failure. With one condition omitted and every other frozen condition kept, the best candidate would have qualified:
- 3 of 10 pairs without the early probe;
- 5 without the norm control;
- 6 without the 2-nat convergence bound;
- 5 without both the early probe and the norm control.

None reaches the 8 the gate needs. These counterfactual scores are descriptive and change no criterion.

By family, over 24 pairs each:

| Family | Opposite early readings | Norm arm left the boundary unresolved | Probe opposite at some layer | Converged within 2 nats |
|---|---|---|---|---|
| cape | 14 | 24 | 24 | 12 |
| dummy | 18 | 14 | 18 | 3 |
| sage | 12 | 20 | 24 | 9 |
| sling | 22 | 16 | 20 | 10 |
| tank | 6 | 18 | 2 | 4 |

Two families had an extra problem:
- **Norm control.** In dummy and sling, the norm-matched irrelevant push often resolved the boundary by itself. Their unresolved boundaries are fragile to a perturbation of the push's size.
- **Tank's probe.** In tank, the push towards sense 1 rarely moved the calibrated probe score below −0.15. The probe showed opposite readings in only 2 of 24 pairs, both in one configuration at one layer.

The sham equalled the clean arm exactly in 120 of 120. These are not independent repeatability trials: the harness reuses some clean and sham results across configurations.

**By unresolved kind.** The addendum asks for results broken down by the kind of unresolved boundary.

| Kind (as the frozen code labels it) | Families | Opposite early readings | Converged within 2 nats | Both |
|---|---|---|---|---|
| conflicting | cape, dummy, sage | 44/72 | 24/72 | 7/72 |
| "weak" | sling, tank | 28/48 | 14/48 | 8/48 |

The addendum's prose defines a weak reading as neither question passing 0.35 nats. The frozen code instead labels every unresolved reading that is not conflicting as weak. Sling (+6.3 and 0.0 nats) and tank (−0.3 and +5.3 nats) have one question committed and the other not. They meet E3, which is the deciding condition, but they are not weak in the prose sense. The kind is descriptive and decides nothing, so this is a harmless inconsistency between text and code, recorded here. No exploration family has both boundary questions within ±0.35 nats, so none is balanced in that strict sense.

**The probe's late reading.** The late probe is kept descriptively, since the final reading is judged by behaviour (addendum v1, change 5). The probe's sense is taken from the sign of its raw score, positive towards sense 0, and compared with behaviour on every arm and clue where behaviour reads a sense (598 readings at each layer). The probe disagreed with behaviour in:
- 102 readings at layer 32;
- 69 at layer 40;
- 62 at layer 48.

The clean and sham readings repeat across configurations, so these counts are not independent accuracy trials.

**The high-coverage pattern from Phase 1 did not extend under the amended Phase 2 procedure.** Phase 1's re-analysis found that the 12–19 additive window (×0.5, ×1 and ×1.5) qualified all four pairs of its two ambiguous families, pad and sage. That re-analysis also found that no configuration exceeded 5 of 32 pairs overall. Phase 2 is not a direct replication of it, because the addendum changed four things:
- the boundary, which now includes the neutral sentence;
- the clue trajectory;
- the probe's calibration;
- the norm control, which is stricter.

Pad is excluded by the new screen. Under that window:
- **sage.** It is the same prefix as in Phase 1, and qualified both its pairs at ×1 and ×1.5, but not at ×0.5.
- **The other four families.** None qualified both its pairs at any strength.
  - Cape failed on early behaviour throughout. One push, or at ×1.5 both, left the boundary unresolved.
  - Tank failed on early behaviour and the early probe.
  - Dummy failed mainly on the gap and the norm control. At ×1.5 it also failed early behaviour and the probe.
  - Sling qualified clue 0 at ×0.5. At ×1, both of its pairs had opposite early readings by behaviour and converged, but the norm control rejected both.

**The screen repeated exactly.** All 192 rows of the rerun screen were identical to attempt 1's apart from their timestamps:
- maximum absolute difference 0;
- 1,344 readings compared, none changing sense;
- the same eligible families, variants and allocation.

Attempt 1 ran on a different pod of the same GPU type with the same software stack. The allocation matched the one the addendum predicted.

## Validity

The attempt is valid.
- **Execution.** The session ran at the frozen commit on a clean tree, on one A100-SXM4-80GB in BF16 (pod 4fg9sgida2t49m, driver 595.112.07, Python 3.12.10, torch 2.6.0+cu124, transformers 4.57.6). The model was the pinned OLMo 3.1 32B Instruct revision (ac0587e4), with every file digest verified before loading. The screen ended at 21:30:06Z and exploration at 21:41:25Z. All five step records exit 0. No roles lock applied, as expected for the first v2 attempt.
- **Copy.** All 15 output files matched their checksums after copying.
- **Adjudication.** The off-pod adjudication with `--frozen c1f6edc` found no audit problem. It reproduced the screen decision, the roles check, the selection and the disposition, and it agrees with the on-pod adjudication.

The raw ledgers are kept outside git with the rest of the attempt at `D:/ic-data/sprint-s3/`:
- `session/screen.jsonl`: 444 KB, SHA-256 `b5e08920…69dc`;
- `session/explore.jsonl`: 300 history arms, 1.38 MB, SHA-256 `8672c524…d372`.

Two folders hold the small auditable files:
- [attempt2/](attempt2/): the attempt as copied from the pod, plus the off-pod adjudication. That is `SHA256SUMS`, the step records, provenance, the session record, the screen decision, the selection and both adjudications.
- [derived/](derived/): the screen comparison and the descriptive breakdown. They are written outside the attempt directory (`D:/ic-data/sprint-s3-derived/`), because the audit rejects files that `SHA256SUMS` does not list.

The first version of this record wrote both derived files into the attempt directory, where a rerun of the adjudication would have failed its file-set check. They were moved, and a rerun then reproduced the off-pod adjudication byte for byte.

Commands, run from the repository root:
```
python -B pilot/sprint/phase2/adjudicate.py D:/ic-data/sprint-s3 pilot/sprint/phase2/phase2-material-v1.json --frozen c1f6edc70957c81ff7cbc57cb93fdf1ef0823833
python -B pilot/sprint/phase2/compare_screens.py D:/ic-data/sprint-s2/session/screen.jsonl D:/ic-data/sprint-s3/session/screen.jsonl pilot/sprint/phase2/phase2-material-v1.json --out D:/ic-data/sprint-s3-derived/screen-comparison.json
python -B pilot/sprint/phase2/describe_explore.py D:/ic-data/sprint-s3/session --out D:/ic-data/sprint-s3-derived/explore-description.json
```
`describe_explore.py` was written after the off-pod adjudication and extended after the result review. It is descriptive and post hoc, applies the frozen pair rule unchanged, and decides nothing.

## What this means

The history instrument failed to qualify; this is not a test of introspection. No report was asked, and nothing here shows that the probe or any readout is broken. Qualifying pairs exist, but on these five exploration families none of the 12 configurations supplied enough of them. Convergence was the largest bottleneck, and the early-behaviour, probe and norm conditions each also bound.

The trade-off between early separation and late convergence appeared on new material as well as Phase 1's. It held on the two pool words never seen in Phase 1 (sling and dummy) and on the new variant of tank. This is an exploratory description, not a fresh validation.

The evidence cannot distinguish among several explanations:
- whether the late difference is a persisting semantic history or persisting transferred donor content;
- how it reaches the clue. The harness runs without a cache, but the clue attends to the pushed positions' keys and values in the same forward pass;
- whether the probe's donor-based calibration transfers to intervention states;
- whether the 2-nat bound on two questions is the right scale for comprehension equivalence. The median absolute late push-arm margin is 11.0 nats over 480 question margins, and no tolerance was calibrated against the eventual report question;
- whether an unresolved boundary means ambiguity or disagreement between the two questions;
- whether the norm control's rejections reflect semantic specificity or general sensitivity to perturbation. It uses one seeded random direction.

Under the frozen rules, this result is recorded and the route reassessed. The 4 December decision counts it as the route's first unsuccessful redesign, and the reassessment considers a genuinely different route. The sprint's stop rule still applies: the route stops if no history configuration has passed validation by 17 December. The six validation families stay fresh for any later validation.

Compute: 0.61 pod-hours, about $1.34 (sprint total about $7.91 of $40).

**Independent result review** ([record](../../reviews/sprint-phase2-v2-result.md)). Codex reconstructed the screen, the allocation, all 36 candidates and the disposition in JavaScript from the raw ledgers and the frozen text, with zero discrepancies. It verified 15 of 15 checksums. It found four moderate issues and one low one, all repaired in this version:
- an overstated attribution and scope;
- the missing breakdown by kind and of the late probe, and the inconsistency between text and code over the weak kind;
- the tie-handling fault in Spearman;
- an overbroad "did not generalise";
- the derived files in the attempt directory (low).
