---
name: introspection-instrument
description: Qualify a probe, task, score or causal intervention before using it to judge model introspection.
---

Read AGENTS.md and docs/study-design.md. State the claim, independent sampling unit, permitted model input, evaluator-only truth, eligible trials, exclusions, strata, metrics and expected uncertainty. Keep pairs and ambiguity families together across splits.

1. Build known-answer semantic examples, a null probe/control and deliberately broken scoring cases. State expected outcomes first. Test the whole measurement path, including token alignment and branches.
2. Use disjoint training/calibration examples for probes; verify against ordinary behavioral readouts. Document ambiguity and mismatches instead of treating a probe as ground truth.
3. Calibrate intervention strength/coverage, sham neutrality, report-task comprehension and chance levels. Determine whether the candidate can actually support the comparison.
4. Estimate required precision by resampling independent families with pairs intact. Freeze threshold and outcome interpretation before confirmation.
5. Record raw outputs, all eligible trials, artifact fingerprints, commit, model revision and tests. Keep a failed instrument separate from a negative model result. Obtain independent review before confirmation.
