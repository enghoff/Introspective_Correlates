# Referent/payload v1 resource2 result: independent raw result review

30 November 2026. Reviewer: fresh read-only Claude general-purpose subagent, used as the fallback because the owner's default Codex reviewer was out of credit until 22:30 IST. Reviewed snapshot `845b7618ed3f1ae6004bd82dc619e0e2740a7e6a`, clean tree before and after. This is criticism, not approval.

## Prompt (summary of the exact brief)

The brief set hard limits: read-only; no model load; no launcher, helper or child run except the child's read-only `--audit` mode; tokenizer files and raw tensors readable; nothing written under D:/ic-data or the repository.

Tasks:

1. Reconstruct the calibration outcome from the raw tensors with independent code: R from the fitted readout, L and red-plus-blue mass from full-vocabulary logits with an FP64 logsumexp, the protocol's line-70 criteria, and the red/blue token identities. Confirm or refute 15/32, every per-group, per-class and per-cell count, and the decomposition.
2. Run the study audit with the captured digest. Verify the manifest digests and the external records, and check that the 128-call stop follows the pre-stated rule with no selection or tuning.
3. Critique the interpretation, including the protocol's fixed red/blue and first/last logical predictions and the readout caveats.
4. State what the result implies for the main question.

## Response record (condensed, not verbatim)

**Reproduction is exact, and there is no validity-critical defect.** The reviewer's own code (archived in [referent-payload-result-v1-scripts/](referent-payload-result-v1-scripts/)) did the following:

- rendered the 64 clear prefixes from `material-v1.json`;
- tokenized them directly with `tokenizers`, matching `encoded-plan.json`, with " red" 2518, " blue" 6303 and " waited" 29215, all single tokens;
- matched all 128 raw files to `events.jsonl`;
- refitted the readout bit-identically to `fitted.safetensors` (relative class-difference norm 0.116);
- recomputed R, L and M with an FP64 logsumexp over 151,936 BF16 logits.

Results:

- **Counts.** 15/32 joint; groups 4/4/3/4; classes 8/16 and 7/16; cells 4/4/3/4. The maximum difference from `derived.json` was 5.0e-16.
- **Readout and coverage.** Readout 32/32 with none unresolved (FIRST +0.557 to +1.204; SECOND −1.377 to −0.852). Coverage 64/64, minimum 0.0511.
- **Answer signs.** L>0, L=0 and L<0 in 62, 2 and 0 of 64; red-expected 15/16, blue-expected 0/16. All 17 failures are margin-only.
- **Feature binding.** Diagnostic boundary features equal the prefix features, and block-14 first-name binding is consistent across all pairs.
- **Audit and external records.** The study audit passes. All 18 manifest digests match. The external records are consistent: window at 8.5 GiB or above across 61 samples; spot 20.4 s after the orchestrator notice and 0.008 s before the window; reservation, exit and receipt; inventory.
- **No prior output.** No earlier neural output exists: the two earlier windows recorded `model_launched:false`, and all preparation manifests are software fixtures.

**Interpretation findings.**

- **A.** "Fixed-colour bias" fits the signs but not the sizes. The crossed design separates the effects on L for suffix 1 and suffix 2:
  - red offset +1.04 and +1.05;
  - first-mentioned person red +1.37 and +0.71;
  - referent tracking +0.23 and +0.18;
  - subject is first −0.09 and −0.21;
  - names at most 0.07.

  In matched referent pairs the effect was positive in 13/16 (suffix 1) and 8/16 (suffix 2, 6 zero), and only 2/16 and 1/16 pairs reached 0.60 nats. "Ignores the referent" is overstated: the answer tracks it weakly, and a last-colour heuristic is contradicted.
- **B.** The protocol's logical comparisons (line 68) are missing:
  - fixed red: 16/32 prefixes, sign agreement 62/64, pass-mark agreement 31/32;
  - fixed blue: 16/32, sign agreement 0/64;
  - first colour: 16/32, sign agreement 32/64, pass-mark agreement 17/32;
  - last colour: 16/32, sign agreement 30/64;
  - ideal referent: 32/32.

  The observed 15/32 is below every constant rule.
- **C.** The readout's 32/32 needs stronger caveats.
  - A surface name-repeat cue determines the class in clear prefixes and would also score 32/32.
  - R carries a first-colour shift of +0.35 anchor units, 18% of the 1.96 separation, which exceeds the bridge's 0.25 tolerance.
  - The 50% two-colour sign baseline is the wrong comparator for a fitted three-outcome readout.
- **D.** BF16 resolution. L moves in 0.125-nat steps, so the 0.30 threshold acts as 0.375 and the two ties are identical logits. The decision is robust to this, with one passing branch within one step.
- **E.** "Answered red" is too strong. Red-plus-blue mass had a median of 0.116 and 0.103; " red" was the top token in 17/32 suffix-1 branches and 0/32 suffix-2 branches, where " the" led in 29/32, and " blue" never led. "Favoured red over blue" is accurate.

**Minor.**

- "Follow the expected colour, not the referent" is muddled.
- The decomposition command was prose, not a runnable script.
- The background-task launch is disclosed but not labelled as a deviation.
- The spurious Sliding Window Attention warning is not explained.
- The orchestrator notice is not digest-bound.

**Implication.** This closes the instance at its calibration gate as a failed instrument. It says nothing about introspection, self-report or past-only transplants. On this template, Qwen2.5-1.5B's next-token colour preference does not reliably reflect even an explicitly named referent. The calibration groups are now exposed. Together with the v2 and v3 behavioural calibration failures, this supports route reassessment, not a redesign of this instrument.

## Investigator answers

There is no change to data, decision or criteria. Corrections are applied in the [result README](../results/referent-payload-v1-resource2/README.md) and the plan:

- the effect table (A);
- the logical-comparison table (B);
- the readout caveats, with no chance value claimed for the 32/32 (C);
- the BF16 step note (D);
- "favoured", not "answered", with the mass and top-token facts (E).

The minor items are fixed too:

- the muddled sentence is rewritten;
- the reviewer's runnable scripts are archived and referenced;
- the background-task launch is labelled as a logged deviation;
- the warning is explained;
- the orchestrator notice is labelled as not digest-bound (already stated).

The commit message of `845b761` and the earlier `decisions.md` entry said "answers red-biased" and "answered red". Both are preserved as history, and a correction entry is appended to `decisions.md`.
