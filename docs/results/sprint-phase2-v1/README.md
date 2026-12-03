# Sprint Phase 2, attempt 1: stopped at the eligibility screen

4 December 2026 (session 20:27–20:43Z on 3 December). Protocol: [sprint Phase 2 addendum v1](../../sprint-phase2-v1.md), frozen at revision 4, commit 09674e2.

## Finding

**Only 3 of the 16 open development families passed the clean-model screen, one short of the 4 that exploration needs. The session therefore stopped, by its frozen rule, before running any history.** The disposition is `screen_too_few_exploration_families`. The eligible exploration families were cape (A), sage (A) and tank (B). In the fresh pool, 8 of 32 words were eligible: kiwi, gag, quarry, cobbler, crown and conductor for validation, and sling and dummy for the reserve. None of these was run with any intervention, so all eight remain fresh for histories.

**The screen was not passed because the 32B resolves most prefixes.** E3 requires the boundary (prefix plus the neutral sentence) to read neither sense.
- In the open families, 44 of 48 prefix variants read a sense there. 21 of them failed on E3 alone.
- In the pool, 85 of 96 variants read a sense. 51 failed on E3 alone.
- The other criteria failed mainly where E3 also failed: E4 (a clue not read) on 17 open and 22 pool variants, E5 (donor histories) on 22 and 20, and E1 (anchors) on 6 pool variants.

**The tilt sentences were strong, not mild.** Variants B and C each add one context sentence meant to lean mildly towards a sense. Instead they decided it outright. The median over open families of the mean absolute boundary margin was 9.6 nats for B and 11.1 for C, against 6.8 for the original prefix A; the chance reference is 0. Only tank B became eligible. A strong tilt also often overrode the clue meant to reverse it (E4) or the donor context meant to set the opposite sense (E5).

**The neutral sentence barely changes the reading.** For the 16 original prefixes, the boundary reading took the same sense as the bare prefix in 15 cases. Two prefixes were unresolved on the bare prefix (pad, sage, as in Phase 1), and three at the boundary (cape, pad, sage). Pad was nonetheless ineligible: its donor histories were not ordered by the probe at layers 32, 40 or 48 (E5). The probe could not separate pad's known-sense histories at the boundary.

Among the 11 eligible families, the unresolved boundary was conflicting in 6: the two questions pointed to opposite senses beyond 0.35 nats. That covers cape and sage, plus 4 of the 8 pool words. It was weak in 5: tank and the other 4 pool words.

## Validity

The attempt is valid.
- **Execution.** The session ran at the frozen commit on a clean tree, on one A100-SXM4-80GB in BF16 (pod zdyppmx5tl6g1y; driver 595.112.07; torch 2.6.0+cu124). The model was the pinned OLMo 3.1 32B Instruct revision, and every file digest was verified before loading. All five step records exit 0.
- **Copy.** Every output file matched its checksum after copying.
- **Adjudication.** The off-pod adjudication with `--frozen 09674e2` found no audit problem. It reproduced the screen decision and the disposition exactly and agrees with the on-pod adjudication.

The raw screen ledger (`screen.jsonl`, 444 KB, SHA-256 `e8b604ce…31788`) is kept outside git with the rest of the attempt, at `D:/ic-data/sprint-s2/`. This folder holds the small auditable files: `SHA256SUMS`, the step records, provenance, the session record, the screen decision and both adjudications.

## What this means

This is a shortage of eligible material, not a test of the hypothesis. No history was run, so nothing here bears on whether a selected configuration validates. The frozen rule asks for a reassessment of the material and the route, recorded in [decisions](../../decisions.md) on 4 December. The reassessment used the open families' full screen readings and only aggregate counts for the fresh pool, so that any change is not tuned on words that may be needed for validation.

Two facts limit the options:
- The screen's eligible rate is low: 3 of 16 for the open families and 8 of 32 for the pool, so about 23% overall.
- The two eligible reserve words cannot serve their stated purpose. A second selection needs six fresh validation families, and two remain.

Compute: 0.44 pod-hours, about $0.97 (sprint total about $6.57 of $40).
