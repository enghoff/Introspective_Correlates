# Independent review of P4 v2 calibration design

Fresh, read-only `/root/v2_design_review`, 2026-11-28. Reviewed only the instrument protocol and authored calibration stimuli before any model scoring.

## Prompt

Check truth, stage separation, neutral adjustment, exact null scope and gates. Return up to three validity-critical issues and the strongest warranted inference in at most 300 words.

## Review

1. Freeze item eligibility and verify each answer's semantics, frame equality and equal token lengths against every actual rendered item. The original water-jug and guitar labels narrowed the intended senses. Specify whether the minimum cosine separation is between prototypes and state the equation.
2. Condition the claim on what the neutral correction measures. A biased baseline can reverse the preferred answer. For actual answer preference require truth-aligned raw margins as well. Distinct early and late sets test decoding across two formats. Scoring the same ambiguous text against different prototypes can change the score without any change in text or history.
3. Use fresh forward calls and verify token and extraction-position equality for all six replays. These nulls qualify repeatability only.

A pass establishes that the two readouts meet prespecified recovery thresholds on the finite authored cases, not causal tracking, within-passage revision, or generalization. Joint chance is unspecified.

## Disposition

Broadened the two answer phrases and required agreement of the raw and adjusted signs. Specified the normalized cosine equation and prototype separation, and used fresh repeat calls with the same prototypes and exact input IDs. The tokenizer rejected two mole answer pairs before model load. Token-only replay identified 4-versus-3 and 5-versus-4 answer lengths. The revised phrases preserve the senses and passed the rendered eligibility check. The hand-authored neutral comparison and all ambiguity baselines remain visible in the ledger. No inference scores were used for these repairs.
