# Independent design review of P4 v1

Reviewer: fresh Codex agent `/root/design_review`, 2026-11-28. Read-only task, no inherited conversation, no results or confirmation data. Reviewed the draft of [protocol v1](../pilot-protocol-v1.md) with AGENTS.md and the design consequence in the novelty challenge.

## Prompt

Review the development feasibility protocol using only those documents. Return at most 450 words with up to three validity-critical defects, one concrete fix or test per defect, and the maximum supported claim. Check readout independence, token and position validity, controls and stopping.

## Reviewer response

P4 can establish whether the intervention changes a measured sense preference in specific passages. Three issues should be resolved before scoring the eight development pairs.

1. **Both readouts can respond to the same donor cue.** Separate questions and anchors protect against direct reuse of fitting material. They still allow transferred donor context to drive agreement. Balance donor frames across senses and add a sense-preserving donor-context control. Predeclare how an early split that also appears under this control affects qualification. Also gate on minimum prototype separation. The current divisor approaches zero for nearly coincident prototypes, so small cosine differences can produce large normalized scores even when the exact-equality fixture passes.
2. **The token checks miss plausible indexing errors.** Matching the last two token IDs and rejecting a shift beyond the boundary leave an in-prefix off-by-one undetected. Save the rendered token IDs and exact indices for patch sites, period readouts, the first clue token, and the next-token logits used for A/B. Verify that the no-question pre-clue run is an exact token prefix of the full run and that A/B are distinct single-token continuations at the rendered answer boundary. Add a deliberately shifted in-prefix patch test and compare the patched prefix logit with the same position in the patched full causal pass.
3. **The norm control can reproduce the qualifying early split.** The protocol records early movement under the norm control, while qualification only requires the control to preserve final behavioral accuracy. Specify the deterministic direction and displacement norm at every site, then predeclare whether a comparable early split under control disqualifies a pair or limits its interpretation. Keep the single pass over all eight pairs and the two-redesign limit. Define which control failures stop scoring globally and which count as nonqualifying pairs in the denominator of eight.

The strongest supported claim is existential and specific to this checkpoint and these passages. Pre-clue residual replacement induced opposite operational sense preferences on two readouts for at least one matched pair, and both arms subsequently favored the clue-supported sense. Final margin similarity is descriptive. Claims about self-report, discrete transitions, or a dedicated transition representation require separate experiments.

## Investigator response before scoring

1. Added the individual donor contexts as same-sense controls. Both donor sets use a complete domain-context sentence followed by the identical host sentence. Added a minimum cosine separation of 0.002. The donor topics and lexical choices can still affect both instruments. The claim remains operational and the publishable causal comparison requires a second route.
2. The protocol now requires logged indices and both patched and clean prefix/full causal logit checks on calibration data. The runtime checks reject a shift within the prefix as well as over its boundary. The harness verifies every diagnostic token prefix and the natural clue boundary.
3. Specified Gaussian per-site noise normalized to match the mean donor displacement against the clean residual. Added global no-op and broken control gates, and per-pair disqualification if control histories split early or behavioral comprehension fails as specified. All eight pairs remain in the denominator.
