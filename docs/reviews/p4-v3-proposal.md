# Independent P4 v3 proposal review

Reviewed before calibration on 28 November 2026 by fresh read-only agent `/root/v3_design_review`. The snapshot was the uncommitted first draft of the proposal based on `72c51f0`. No model was run and no confirmation material was available.

## Prompt

Review only AGENTS.md, the v3 draft, the v2 result review and the v2 protocol. Use read-only inspection with no experiments, weights, writes or confirmation data. Assess whether the lexical role swap, crossed question and answer scoring, common prototype coordinate, replay and gates address v2's weaknesses and distinguish assignment from surface shortcuts. Flag overlapping gates, leakage, denominator ambiguities and fixes before freeze. Return prioritized issues and the strongest warranted inference in at most 300 words.

## Reviewer response

1. **Test whether the readouts follow the assignment.** Matching both topics controls topic presence. The swap can still change name–cue proximity, sentence position, or overlap with an answer. Hold the queried name, question strings, answer tails, and extraction position fixed within each pair. Add same-sense counterfactuals that change names, order, and proximity, plus sense reversals that preserve the nearest cue. Audit these shortcuts and independently verify the rendered passages’ intended senses before inference.
2. **Specify what the behavioral gate establishes.** Paired differences cancel fixed offsets when both arms share the same rendered views and baselines. Both arms can still favor the same raw answer, and averaging can hide a reversed adjusted paraphrase. Report both patterns and interpret the adjusted call as evidence relative to the neutral passages. The 5/6 complete-pair gate already implies 10/12 correct endpoints and 5/6 per sense per phase. The family gate adds coverage. Freeze denominators for 12 positives and six matched pairs per phase, six clue-only replay pairs total, and the required cross-phase replays per family. Specify strict inequalities and missing-run handling.
3. **Verify the common probe coordinate and the broken controls.** Pooled prototypes address v2’s bank-induced reversal. Freeze the pooling order, extraction rule, and prototype fingerprints. Identical clue-only branches test repeatability. Use the counterfactuals to test cue dependence. A label-swap fixture needs independently fixed truth. Preserve the tokenizer-boundary, prototype-degeneracy, and omitted/duplicate-row checks.

A pass would support sense discrimination on the authored contrasts across three families using family-specific anchors. Establishing interpretive revision still requires independently verified matched-text histories. Report tracking requires a separate assay.

## Disposition

Added matched token multisets, fixed queries and nearest cues, companion pairs, independent rendered truth verification and a text-only audit. The proposal now identifies the logical consequences of the pair gate, sets the replay denominators and pooling order, and distinguishes wording and relative shifts. The scorer fixture checks a reversed view and within-pair identity. The tokenizer-only development fixture tests one exact assignment swap on an excluded family. These are implementation checks. The draft family texts also passed tokenizer preflight. Auditing the exact rendered truth ledger and qualifying the Linux runner remain prerequisites to freezing a scored protocol. [Updated proposal](../p4-instrument-v3-proposal.md).
