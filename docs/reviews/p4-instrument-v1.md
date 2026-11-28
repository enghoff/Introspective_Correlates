# Independent instrument review of P4 v1

Reviewer: fresh Codex agent `/root/instrument_review`, 2026-11-28. Read-only. No inherited context or history outcomes. Reviewed the frozen protocol and runner at `16c147b`, plus the completed [calibration](../results/p4-v1/README.md).

## Prompt

Review whether calibration and the production scoring path are adequate for the development-only P4 comparison. Read only the protocol, named code, calibration manifest and summary, and at most two selected rows plus the control summary. Return at most 400 words. Focus on mismatched indices, gate correctness, causal contamination, and the maximum supported claim.

## Reviewer response

**P4 can proceed as a development-only comparison after one missing index test.** Calibration reached 11/12 joint classifications against the 10/12 gate. Family counts were 4/4, 4/4 and 3/4, and sense-index counts were 6/6 and 5/6. All nine controls passed, and the event digest matched the manifest. Balanced binary guessing is 50% for a single semantic decision. The joint criterion has no defined chance rate.

**Before scoring histories.** The synthetic test checks the sign of already-selected logits. It misses the frozen requirement to verify selection of the sequence position and label IDs from known logits. Run a model-free fixture through the scoring path with distinct logits at the final and penultimate positions, nonadjacent A/B IDs and both option orders. Verify that shifting the position or substituting an ID fails. The two inspected rows used the final input position for both readouts. The causal fixture scored clue target position 30 from logit position 29, with a prefix/full discrepancy of 0 nats and a sham label discrepancy of 0 nats.

**Gate robustness.** The analyzer accepts any nonempty map of true control flags and can count duplicate rows. The current artifact has all nine required flags. Before authorizing histories, verify 12 unique planned `(family, expected, passage)` entries and the exact control names. Add omission and duplicate corruption fixtures before future gate reuse.

**Claim scope.** The intervention edits the early probe token, and both readout branches can recover the same donor trace. The late branch replays the patch, so a clue-supported late judgment is compatible with continued donor information. A positive result supports a preference contrast across donor assignments in these examples. The clean arm need not lie between the two assignments. Report the eight planned pairs and coverage across the four shared prefixes. The design does not establish endogenous revision, erasure of alternative senses or self-report validity.

## Investigator disposition

Before opening the history phase, ran `python pilot/tests/instrument_sentinels.py E:/ic-data/p4-v1-calibrated/events.jsonl`. The real score-selection path returned the frozen fixture margins of 5 and 6 nats in each option order. Wrong-row and wrong-ID fixtures failed that comparison. The file matched every frozen calibration passage exactly once and all nine expected true flags. Synthetic duplication and flag removal were both rejected. The test was external to the scoring code and left the calibrated code and criteria intact. The next protocol revision should incorporate complete artifact validation into the runner's own gate.

The claim stays at an operational contrast across donor assignments with equal final preferences. A claimed change in which state is used outside the diagnostic branches needs an intervention or readout that cannot reuse the transplanted context cue.
