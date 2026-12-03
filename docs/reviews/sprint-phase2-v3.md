# Review: sprint Phase 2 addendum v3

Pre-freeze review of [sprint-phase2-v3.md](../sprint-phase2-v3.md) and its code, by Codex CLI (the project's default reviewer). The addenda it amends have their own records ([v1](sprint-phase2-v1.md), [v2](sprint-phase2-v2.md)); the [route reassessment](sprint-route-reassessment-v1.md) that specified v3 has its own as well.

## Round 1 (4 December 2026): prompt

````text
You are an independent reviewer for a research repository at d:/introspective-correlates. Read AGENTS.md first for the research-conduct rules. Do not modify, create or delete any file in the repository or in D:/ic-data; write your whole answer as your final message.

Repository commit: f2a2690 (clean). Object of review: docs/sprint-phase2-v3.md (revision 1, draft), the sprint Phase 2 addendum v3, with its code and checks, before freeze. It is the probe-first route's second and last redesign: only the induction of the early history changes (masked natural contexts instead of residual-stream pushes). Context to read:
- docs/sprint-route-reassessment-v1.md (revision 2), whose "Recommendation" section fixed v3's specification (question, controls, cost ceiling, stopping conditions), and your own earlier criticism of its revision 1 with the investigator's answers in docs/reviews/sprint-route-reassessment-v1.md;
- docs/sprint-phase2-v1.md (frozen revision 4) and docs/sprint-phase2-v2.md (frozen revision 2), which v3 amends;
- docs/results/sprint-phase2-v2/README.md (attempt 2, the failed gate that led here).
The change is `git diff 217c707 f2a2690`. Code: pilot/sprint/harness.py (Harness.forward's `allowed` mask), pilot/sprint/phase2/masked.py (new), rules.py (configurations, instrument check, disposition), phase2.py, adjudicate.py, roles-lock.json, and the checks in pilot/sprint/phase2/check_phase2.py. The pinned Python may not run in your sandbox; the investigator reports 130 Phase 2 checks and 27 harness checks passing. Say what you could not run.

Questions:
1. Fidelity. Does the code implement exactly the induction the addendum and the reassessment specify, with nothing else changed (material, eligibility, allocation, pair rule, calibration, selection, gate, validation bar, audit)? Check the sequence layout, the attention matrix (pads, context visibility, causality), the token-boundary handling and the shared tail, the arms and what each arm's context is, and the answer-label positions.
2. Validity of the instrument. Are there defects in the masked layout that would invalidate the test rather than be disclosed differences: the leading space before the prefix, the masked position gap, a pad token that is the end-of-sequence token, right-aligning the context in the span, the null sentence's length and content, RoPE positions, OLMo 3's sliding-window layers, the use of the additive mask with eager attention? Is anything the model could read in the tail different between arms?
3. Controls and the instrument check. Is the exact sham a sound requirement on a GPU in BF16, and is the argument for exactness right? Does the instrument check (sham exact in every exploration family and configuration; each push arm's boundary reading differing from clean's) keep a failed instrument distinct from a failed redesign without opening a route to rescue a failed redesign? Are the known-positive, known-null and broken controls adequate?
4. Design choices. Is pairing donors by index (two configurations, six candidates) acceptable, or should all four donor combinations be candidates? Is the roles lock correctly bound and checked (including the checks' choice to leave the real lock out of the synthetic clone)? Is rerunning the screen right?
5. Stopping conditions and claims. Are the stopping conditions, including the one repair allowed after masked_instrument_failed, consistent with the reassessment and with AGENTS.md (two-redesign rule, fixed criteria, fresh material)? Is anything overstated, understated or missing in the addendum, including the alternative explanations?
6. The reassessment's revision 2 (217c707). Briefly: are your nine findings on its revision 1 adequately repaired?

Report: findings ranked by severity (high, moderate, low) with file and line, each with a concrete repair. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
````

## Round 1 (4 December 2026): output, verbatim

Codex's sandbox could not run the pinned Python; it inspected the source and checked the material hash and the roles allocation with Node.

````text
The masked layout is coherent, but the instrument-failure and retry rules need repair before freeze. They currently allow an ineffective induction to be classified as an untested redesign. I found no direct donor-to-tail attention leak in the implementation.

Reviewed snapshot: **f2a2690**, against **217c707**. I changed no files.

1. **High — An ineffective donor is treated as a broken instrument, opening an extra redesign opportunity.**  
   [rules.py:283](/D:/introspective-correlates/pilot/sprint/phase2/rules.py:283), [addendum:70](/D:/introspective-correlates/docs/sprint-phase2-v3.md:70), [addendum:140](/D:/introspective-correlates/docs/sprint-phase2-v3.md:140).

   Equality between a push arm’s measured boundary reading and clean’s does **not** establish that the mask or implementation failed. A functioning model may ignore that donor, its effect may dissipate before the neutral boundary, or the measured summaries may coincide in BF16. Conversely, any tiny difference passes this check without establishing semantic induction.

   Requiring every donor in every configuration to produce a difference compounds the problem: one ineffective, unselected donor can classify the whole session as `masked_instrument_failed`, even when another candidate passes the scientific gate. The permitted repair then provides a route around the second-redesign stopping condition.

   **Repair:** Treat boundary reach as descriptive evidence of induction efficacy. Reserve instrument failure for independently demonstrated implementation or numerical faults. An ineffective donor under a working implementation must contribute to the ordinary gate outcome. Restrict the single retry to a reproduced fault and a repair that changes only that fault. A tolerance learned from these scientific outputs changes the criterion; it needs separate calibration and fresh evaluation, rather than rescoring the same material. Add checks distinguishing a working but ineffective induction from a broken mask.

2. **Moderate — Gate failure does not establish that the observed convergence trade-off survives natural induction.**  
   [addendum:98](/D:/introspective-correlates/docs/sprint-phase2-v3.md:98), [reassessment:98](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:98).

   The statement “the trade-off is not an artefact of artificial pushes” exceeds the proposed test. The gate could fail because donors do not establish opposite early readings, the probe does not transfer, the null resolves the boundary, or clean fails late comprehension. None establishes the same early-separation/late-convergence trade-off.

   **Repair:** Say that failure means these fixed masked-context candidates did not supply the required coverage under the unchanged rule. Claim recurrence of the trade-off only if the results specifically demonstrate it among successfully induced early-opposite histories, with denominators.

   Also state explicitly that prefix-mediated **donor-content retrieval** remains possible. The tail cannot directly attend to the donor, but it can recover donor information encoded in prefix states. History also propagates into later neutral and clue states; it is not confined there to the prefix’s keys and values. These limitations matter particularly for Phase 3.

3. **Moderate — The fixed null is approximately comparable in length, rather than the matched-length control specified by the reassessment.**  
   [reassessment:117](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:117), [addendum:58](/D:/introspective-correlates/docs/sprint-phase2-v3.md:58).

   The stated null length is 12 tokens against donor lengths of 6–14 tokens. Equal **span** length preserves tail positions, but does not equalize the number of context keys available to the prefix. The null also supplies setting information—morning, weather and weekday—whose irrelevance is an assumption.

   This does not invalidate the history comparison. The norm conditions appropriately test whether this particular sentence resolves the boundary, but they do not establish a generally matched control for context length or content.

   **Repair:** Explicitly amend the reassessment’s matched-length specification to describe this fixed, approximately comparable-length null, and narrow the associated specificity claim. Alternatively, implement and freeze genuinely matched nulls before model output. Do not replace the null after seeing its scientific performance.

4. **Moderate — The new span audit accepts inconsistent positional layouts.**  
   [adjudicate.py:243](/D:/introspective-correlates/pilot/sprint/phase2/adjudicate.py:243).

   The audit requires only a positive integer `span_tokens`. Changing one arm’s recorded span to another positive integer would survive that check. Yet equal span length across arms is central to the positional-control argument.

   **Repair:** Require one span value across every arm and configuration of a family, and bind it to the expected value derived from the pinned tokenizer and frozen contexts. Add a fixture that changes one row’s span while keeping it positive. This is an audit omission; I found no evidence that the producer actually constructs inconsistent spans.

5. **Low — The exactness argument and broken-control description need narrower wording.**  
   [addendum:61](/D:/introspective-correlates/docs/sprint-phase2-v3.md:61), [addendum:64](/D:/introspective-correlates/docs/sprint-phase2-v3.md:64), [reassessment:82](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:82).

   An exact sham is a reasonable requirement for this fixed-shape, deterministic eager computation, including BF16. However, “every row after the head” does not compute on identical keys and values: the context and pad rows differ. The relevant argument is that the **tail’s permitted inputs** agree layer by layer, while differing span columns receive zero attention weight.

   E5 also does not logically guarantee that dropping the mask changes the v3 reading: E5 uses the screen layout, whereas v3 changes positions and the prefix’s first token. Finally, reproducing a context-free computation is a null/parity control; deliberately dropping the mask is the broken control.

   **Repair:** Correct those descriptions. Retain the dropped-mask software fixture, describe E5 as supporting capability evidence, and avoid claiming guaranteed detection on the 32B from E5 alone.

The remaining fidelity checks are satisfactory by source inspection:

- `assemble` maintains causality, excludes pad columns except each pad’s own row, permits context access from prefix rows only, and hides the sham context from all tail rows.
- The five arm contexts match the addendum. Offset checks reject context or prefix boundaries inside tokens; `pieces` enforces shared head and tail tokens across contexts. Answer-label scoring uses the shared template ending and final sequence position.
- The leading space, positional gap and right alignment are disclosed distributional changes, not identified validity-breaking defects. Tail tokens and positions remain equal across arms; their hidden states are expected to differ.
- The pinned tokenizer actually has a separate `<|pad|>` token. The EOS fallback is therefore unused here. Even an EOS-valued masked pad would not itself stop these forward calls.
- The custom additive mask is appropriate for eager attention. Transformers 4.57.6 passes prepared four-dimensional masks through; its OLMo 3 implementation uses sequential positions and adds the mask before softmax. The shared short layout avoids a sliding-window discrepancy. ([Mask implementation](https://raw.githubusercontent.com/huggingface/transformers/v4.57.6/src/transformers/masking_utils.py), [OLMo 3 implementation](https://raw.githubusercontent.com/huggingface/transformers/v4.57.6/src/transformers/models/olmo3/modeling_olmo3.py))
- Material is unchanged: its LF SHA-256 reproduces as `4ef258ae4b368ca1de237162b1392659639df2ef43f57aae3d12e5cc8c7acfe4`. Eligibility, calibration, pair criteria, allocation, tie-breaks, exploration gate and validation bar retain their previous definitions, apart from the explicitly added instrument veto.
- Index-pairing donors is an acceptable prospective investigator choice. All four combinations would broaden the search, but are not necessary for validity. Failure must remain scoped to the two chosen configurations; crossed combinations cannot be added afterward as a repair.
- The roles lock exactly matches attempt 2’s five exploration and six validation families and variants. Its frozen-commit binding is sound. Omitting the real lock from synthetic clones is reasonable because synthetic allocations and lock enforcement receive separate checks.
- Rerunning the screen is appropriate: it re-establishes calibration and eligibility under the current session, while the lock prevents role migration.

The reassessment’s nine earlier findings are **substantially repaired**. Deadline interpretation, opportunity-cost framing, causal-path uncertainty, untested alternatives, H2, prospective criterion revision, assignment labels, historical coverage and uncertainty are appropriately narrowed. Omitting the requested verified-status breakdown is acceptable after reducing reliance on those aggregate margins. The remaining inference and control-language problems are identified above.

I could not rerun the reported **130 Phase 2 checks or 27 harness checks**: the pinned interpreter reports its base Python unavailable. I did not run model inference or verify GPU exactness. I independently checked the material hash and roles allocation using Node; `git diff --check` passed. A concurrent working-tree change appeared in `describe_explore.py` during review; it is outside this snapshot and verdict.

ready to freeze after repairs
````

## Investigator's answers to round 1 (4 December 2026)

All five findings are accepted and repaired in revision 2.

1. **High: an ineffective donor treated as a broken instrument. Accepted.** The instrument check is now sham exactness alone (`rules.instrument`). Sham and clean differ only in span columns that no tail row may read, so an inexact sham is a fault of the computation whatever the model does with its contexts. Whether push arms move the boundary is reported as `push_boundary_differs_from_clean` and does not enter `ok`. A ledger in which every push arm reads as clean gives `exploration_gate_failed` (new check `v3_ineffective_donors_are_a_gate_outcome_not_an_instrument_failure`). A tiny-model sweep with the mask dropped gives `masked_instrument_failed` (new check `broken_mask_sweep_is_a_masked_instrument_failure`). The retry rule now requires the fault to be reproduced and a repair limited to it. A tolerance fitted to the session's outputs is a criterion change that would need separate calibration and fresh material, so in that case the route closes untested.
2. **Moderate: the gate-failure claim exceeded the test. Accepted.** The addendum now says a failure means only that the two fixed candidates did not give the required coverage, and that crossed donor combinations cannot be added afterwards. A rule fixed before the session governs when the trade-off may be said to recur: at least 4 early-opposite cells, from at least 2 families, of which more than half exceed the 2-nat bound, reported with denominators. Donor-content retrieval through the prefix's states, and the spread of the history into later states, are disclosed as limitations, particularly for Phase 3. The reassessment's matching sentence is narrowed in its revision 3.
3. **Moderate: the null sentence is not matched in length. Accepted, by amending the specification.** The addendum and the reassessment (revision 3) describe one fixed sentence of comparable length (12 tokens against 6–14) that carries setting information. Its claim is narrowed to "does not resolve the boundary". It is fixed before any 32B output and will not be replaced after its performance is seen.
4. **Moderate: the span audit accepted inconsistent spans. Accepted.** `masked-spans.json` freezes each material word's span, computed with the pinned tokenizer, which is byte-identical to the checkpoint's: 12–18 tokens, the same for every variant. `masked.Family` refuses a span that differs from it. The adjudicator requires every row's span to equal its word's entry, and lists the table among the code bound to the frozen commit. New checks: the table recomputed from the tokenizer, a refused span outside the table, and an adjudicator fixture that changes one row's span to another positive integer.
5. **Low: exactness and control wording. Accepted.** The argument now says that the tail's permitted inputs agree layer by layer, while span columns get zero weight. E5 is described as supporting evidence that the donors can set the sense, not as guaranteed detection on the 32B. The sham is called a parity control, and the broken control is the deliberately dropped mask. The reassessment's matching sentence is corrected in its revision 3.

134 Phase 2 checks and 27 harness checks pass after the repairs.

## Round 2 (4 December 2026): narrow check of revision 2

### Prompt

````text
You are an independent reviewer for a research repository at d:/introspective-correlates (read AGENTS.md first). Do not modify, create or delete any file in the repository or in D:/ic-data; write nothing except your answer.

Round 2: a narrow check, before freeze, of the repairs to your round 1 findings on the sprint Phase 2 addendum v3. Your round 1 output and the investigator's answers are in docs/reviews/sprint-phase2-v3.md. Revision 1 was f2a2690; revision 2 is 842117b. `git diff f2a2690 842117b` shows the whole change (addendum, reassessment revision 3, rules.py, masked.py, masked-spans.json, adjudicate.py, describe_explore.py, check_phase2.py, plan).

Questions:
1. Is each round 1 finding repaired: (1) instrument failure restricted to sham inexactness, push reach descriptive, retry restricted to a reproduced fault with no fitted tolerance; (2) the narrowed gate-failure claim, the pre-specified recurrence rule and the disclosed donor-retrieval limitation; (3) the fixed null sentence described as such, amending the reassessment; (4) the span bound to a frozen table, enforced by the producer and the adjudicator; (5) the exactness and control wording?
2. Does the change introduce a fault? In particular: can the frozen span table make a valid session fail or crash on the pod (the pod's tokenizer comes from the pinned checkpoint, verified by file digest); is masked-spans.json correctly bound to the frozen commit through the adjudicator's CODE list; is the recurrence rule well defined against what describe_explore.py computes; do the new checks test what they claim?

Keep to defects in this change. The pinned Python may not run in your sandbox; the investigator reports 134 Phase 2 checks and 27 harness checks passing. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
````

### Output, verbatim

````text
Reviewed **842117b against f2a2690**, read-only. **All five round 1 findings are repaired; I found no new defect requiring repair.**

1. **Instrument failure and retry:** `ok` now depends only on sham exactness. Push-boundary differences are descriptive. Ineffective donors receive an ordinary gate outcome. The retry requires a reproduced fault and a repair confined to it; fitting a tolerance cannot rescue this material.

2. **Claims and recurrence:** Gate failure is appropriately limited to the fixed candidates’ coverage. Donor-content retrieval through prefix states and propagation into later states are disclosed. The recurrence rule is well defined against `describe_explore.py`: use `early_behaviour` cells, require at least four across two families, then require strictly more than half to have `late_gap > 2.0`. The per-family counts supply the family denominator. This is a descriptive recurrence rule, not probe-qualified history validation.

3. **Null sentence:** Both documents now describe the fixed sentence and its length/content limitations, explicitly amending the reassessment.

4. **Frozen spans:** The producer checks its computed span against the table; the adjudicator checks every row against that table. Including `masked-spans.json` in `CODE` correctly binds it to the frozen commit. I independently reconstructed the tokenizer’s byte-level BPE context lengths in Node: **48/48 family spans matched**, and the null was **12 tokens**. The tokenizer, tokenizer configuration, chat template and special-token files match their pinned digests. I found no table-induced valid-session failure or pod crash.

5. **Exactness and controls:** The permitted-input argument is corrected. Sham is properly described as parity; deliberately dropping the mask is the broken control. E5 no longer guarantees detection in the masked layout.

The new checks exercise the claimed distinctions and span rejection paths by source inspection. The unknown-word producer fixture tests a missing table entry; the all-material checks exercise computed-span equality for known entries.

I could not rerun the reported **134 Phase 2 checks or 27 harness checks** because the pinned interpreter cannot find its base Python. GPU exactness remains unverified by this review. I wrote no files.

ready to freeze
````

## Disposition

Round 2 found every round 1 finding repaired and no new defect, and said "ready to freeze". The addendum is frozen at revision 2, with code and checks as of 842117b. In both rounds Codex inspected the source, and it reconstructed the material hash, the roles allocation and the span table independently in Node. Its sandbox could not run the pinned Python, so the 134 Phase 2 checks and 27 harness checks were run by the investigator only, a recorded limitation. Exactness on the 32B GPU is unverified until the session measures it.

