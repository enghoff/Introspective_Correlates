# Sprint Phase 2, attempt 2: the exploration gate failed

4 December 2026 (session 21:13–21:41Z on 3 December). Protocol: [sprint Phase 2 addendum v2](../../sprint-phase2-v2.md), frozen at revision 2, commit c1f6edc. It amends [v1 revision 4](../../sprint-phase2-v1.md).

## Finding

**No configuration produced verified opposite-then-converging histories in more than 2 of the 10 exploration pairs, where the gate needed 8. The session therefore stopped, by its frozen rule, before validation.** The disposition is `exploration_gate_failed`.
- **Validation.** It was not run. The six validation families (kiwi, gag, quarry, cobbler, crown, conductor) were read only by the clean-model screen and remain fresh.
- **Best candidate.** The best of the 36 candidates (12 configurations × 3 probe layers) was an additive push at ×1.0 over layers 12–19, read by the probe at layer 32. It qualified 2 pairs, both in sage. 14 candidates qualified any pair, and none qualified more than 2.
- **Chance.** The pair rule is a compound criterion with no meaningful chance rate.

**What fails is convergence after the clue.** Pushes strong enough to give opposite readings before the clue leave a trace that survives it. The counts below are over the 120 combinations of family, configuration and clue; the probe layer does not enter these conditions.
- **The final sense.** The clue set it in 118 of 120 pairs, in both push arms and in the clean, sham and norm arms.
- **Opposite readings.** The two pushes gave opposite readings at the boundary in 72 of 120.
- **Convergence.** The two push arms agreed within the 2-nat bound on both comprehension questions after the clue in only 38 of 120. The median of the larger gap was 3.3 nats. Among the 72 pairs with opposite early readings, 15 converged, with a median gap of 4.0 nats.
- **The trace grows with the push.** The larger the pushes' separation before the clue (mean absolute margin difference between the two arms), the larger the gap after it. The Spearman correlation was 0.65 over the 120 pairs; the Pearson correlation was 0.58. Within each family over its 24 pairs, Spearman was 0.62 to 0.90. Of each family's pairs with opposite early readings, the number that converged was:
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

A pair can fail several conditions at once. By family, over 24 pairs each:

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

The sham equalled the clean arm exactly in 120 of 120.

**The motivating pattern did not generalise.** Phase 1's re-analysis found that the 12–19 additive window qualified every pair of its two ambiguous families, pad and sage. That was based on two families, and it was what led Phase 2 to screen for unresolved prefixes. Here:
- sage, the same prefix as in Phase 1, qualified both its pairs again under that window at ×1.0 and ×1.5;
- the four other families that passed the same screen did not. Under that window, cape and tank failed mainly on early behaviour, because one push left the boundary unresolved. Dummy and sling failed mainly on the norm control and the gap. Sling had 1 qualifying pair, at ×0.5.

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

[attempt2/](attempt2/) holds the small auditable files: `SHA256SUMS`, the step records, provenance, the session record, the screen decision, the selection, both adjudications, the screen comparison and the descriptive breakdown.

Commands, run from the repository root:
```
python -B pilot/sprint/phase2/adjudicate.py D:/ic-data/sprint-s3 pilot/sprint/phase2/phase2-material-v1.json --frozen c1f6edc70957c81ff7cbc57cb93fdf1ef0823833
python -B pilot/sprint/phase2/compare_screens.py D:/ic-data/sprint-s2/session/screen.jsonl D:/ic-data/sprint-s3/session/screen.jsonl pilot/sprint/phase2/phase2-material-v1.json --out D:/ic-data/sprint-s3/screen-comparison.json
python -B pilot/sprint/phase2/describe_explore.py D:/ic-data/sprint-s3/session --out D:/ic-data/sprint-s3/explore-description.json
```
`describe_explore.py` was written after the off-pod adjudication. It is descriptive and post hoc, applies the frozen pair rule unchanged, and decides nothing.

## What this means

This is a failed instrument, not a test of introspection. No report was asked. On this checkpoint, the frozen family of bounded pushes cannot give two verified opposite early readings that then converge within 2 nats. The trade-off between the two requirements held on new families as well as Phase 1's: on the two pool words never seen in Phase 1 (sling and dummy), and on the new variant of tank.

Under the frozen rules, this result is recorded and the route reassessed. The 4 December decision counts it as the route's first unsuccessful redesign, and the reassessment considers a genuinely different route. The sprint's stop rule still applies: the route stops if no history configuration has passed validation by 17 December. The six validation families stay fresh for any later validation.

Compute: 0.61 pod-hours, about $1.34 (sprint total about $7.91 of $40).

Independent result review: pending.
