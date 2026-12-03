# Sprint route reassessment after Phase 2 attempt 2

4 December 2026. **Status: revision 3, after Codex criticism** ([review](reviews/sprint-route-reassessment-v1.md)); revision 3 makes three narrowing corrections from the review of addendum v3 ([record](reviews/sprint-phase2-v3.md)). It is model-free and uses no new model output. The exploration ledger it analyses is open development material, and no validation family has been read beyond the clean-model screen. One software-only probe on a tiny random model is reported, as a feasibility fact for option D.

## Question and decision

Under the [Phase 2 addendum](sprint-phase2-v1.md), a failed exploration gate means the result is recorded and the route reassessed. The [4 December decision](decisions.md) counts [attempt 2](results/sprint-phase2-v2/README.md) as the ambiguous-prefix selection route's first unsuccessful redesign. It requires the reassessment to consider a genuinely different route.

The question is what to do with the time and budget before the sprint's stop rule applies. The rule stops the route if no history configuration has passed validation by 17 December. It concerns history validation only. The sprint's schedule puts Phase 3 (reports) in the same fortnight, but the rule does not require a qualified report readout by that date.
- **Milestone 2** of the [study design](study-design.md) is two verified opposite early readings of identical text that converge on the same final reading, validated on fresh families.
- **The resources.** 13 days and about $32 of the sprint's $40. The two Phase 2 sessions cost about $0.97 and $1.34.
- **The rules.** The two-redesign rule permits one more redesign before stepping back; it does not require one. Closing is a permissible opportunity-cost decision.

So the choice is between:
- spending the route's second and last redesign on the strongest untested alternative, with a fixed question, controls, gate, cost ceiling and stopping condition;
- closing now.

## What the sprint has established

All counts are on OLMo 3.1 32B Instruct (revision ac0587e4), in BF16, at the frozen criteria. Correlations are descriptive, with zero as the no-association reference. They carry no population uncertainty estimate: the five families were selected, and pairs share prefixes, donors and clean readings.

1. **Phase 1, the 16 open development families** ([exploration log](results/sprint-probe-first-v1/exploration-log.md)). This was exploratory behavioural scoring, not one frozen census.
   - **Readouts.** They are calibrated on clear senses. The probe beat a bag-of-context baseline by only 5–15 points, and its transfer to intervention states is uncertain.
   - **What was searched.** Residual-stream pushes at the ambiguous word:
     - six 16-layer ranges;
     - 8-layer windows starting at layers 0, 4, 8, 12 and 16, plus 0–15 and 8–23;
     - single layers 2, 6, 10, 14, 18 and 22;
     - additive pushes from ×0.5 to ×4, and replacement by a donor mean;
     - a simulated strength titration.
   - **What it did not cover.** Other positions, attention heads, and key-specific or value-specific edits.
   - **Results.** At most 5 of 32 pairs per configuration met the P4 pair rule, and the titration reached at most 6 of 32. What failed most was the 2-nat convergence after the clue. Only the two ambiguous families, pad and sage, qualified often.
2. **Phase 2 attempt 1** ([result](results/sprint-phase2-v1/README.md)). Requiring an unresolved boundary left 11 of 48 families eligible: 3 of 16 open and 8 of 32 fresh pool words. The tilt sentences decided the sense rather than leaning towards it.
3. **Phase 2 attempt 2** ([result](results/sprint-phase2-v2/README.md); [independent result review](reviews/sprint-phase2-v2-result.md), zero discrepancies).
   - **The gate.** Five exploration families, two of them never seen in Phase 1. The best of 36 candidates qualified 2 of 10 pairs, where 8 were needed.
   - **Final sense.** Over the 120 combinations of family, configuration and clue, the clue set it in 118.
   - **Convergence.** Of the 72 pairs with opposite early readings, 15 converged within 2 nats. The gap grew with the pre-clue separation: Spearman 0.65 overall, and 0.58–0.91 within each family.
   - **Interpretation.** Convergence was the largest bottleneck, not the only one, and the trade-off is operational under these measurements, not an identified mechanism.

Three further facts are post hoc and descriptive. They are computed by `pilot/sprint/phase2/describe_explore.py` from `D:/ic-data/sprint-s3/session/explore.jsonl`; the output is in [derived/](results/sprint-phase2-v2/derived/).

- **The final readings are decisive on the two comprehension questions; the arms differ in strength.**
  - **The arms.** The labels below are assignments: "pushed against the clue" and "pushed towards it". Only 72 of the 120 combinations had verified opposite early readings, and the clean readings repeat across configurations.
  - **Final margins.** Measured towards the clue's sense, over 240 question readings per arm, the medians were 11.0 nats unpushed, 9.4 pushed against the clue and 12.3 pushed towards it.
  - **Direction.** The arm pushed against the clue ended weaker than the unpushed arm in 221 of 240 readings, and the arm pushed towards it stronger in 226.
  - **Size.** The median gap was 23% of the weaker arm's margin, over the 238 readings in which both push arms leaned towards the clue's sense.

  Two caveats apply. Decisive forced-choice margins do not show that the rejected content is absent, nor that the difference is only confidence. The [novelty survey](novelty-challenge.md) records a related observation in smaller models (Li et al., arXiv:2405.16042): models kept endorsing the rejected proposition after disambiguation. Lingering misinterpretation in human garden-path reading (Christianson, Hollingworth, Halliwell and Ferreira, 2001, *Cognitive Psychology* 42, 368–407; checked from its abstract and citing work only) is an analogy, not evidence that the same mechanism is measured here.
- **Relaxing any single condition would not pass the gate in attempt 2.** With every other frozen condition kept, the best candidate would qualify:
  - 6 of 10 pairs without the convergence condition;
  - 5 without the norm control;
  - 3 without the early probe;
  - 5 without both the probe and the norm control.

  Changing one condition cannot rescue this attempt. That does not show that every future design would need several conditions relaxed.
- **Most explored boundaries are "unresolved" because the two questions disagree, not because both are near zero.** The clean boundary margins, positive towards sense 0, were:

  | Family | Question 1 | Question 2 |
  |---|---|---|
  | cape | +0.9 | −6.9 |
  | sage | +1.0 | −9.4 |
  | sling | +6.3 | 0.0 |
  | tank | −0.3 | +5.3 |
  | dummy | +1.3 | −0.5 |

  In 4 of the 5 families, one question passes 5 nats. None has both questions within ±0.35 nats. Sage, the one family that qualifies, is among the most conflicting. The data cannot say whether the disagreement reflects question wording or other effects of context and readout. Nor can these histories test whether truly balanced prefixes would help: the balance hypothesis is untested here, not disproved.

## Options

**A. Another residual-stream push design.** This would try other positions, attention heads, or key-specific or value-specific edits. Phase 1 searched layers and strengths widely but did not cover these. The trade-off held across everything it did cover, and on attempt 2's new families. The clue does attend to the pushed positions' keys and values, so that is a possible propagation path. Nothing here shows that a narrower edit would separate the early readings without moving the final comprehension margins. *Untested, with weak grounds for optimism.*

**B. A prospective change to the comprehension criterion.** The 2-nat bound limits two comprehension questions, not the internal trace in general, and it was never calibrated against the report question.
- **What is ruled out.** Using a changed bound to rehabilitate attempt 2 is retrospective rescue and is ruled out.
- **What remains possible.** Prospective recalibration: setting a tolerance with known-positive, known-null and broken controls, recorded as a criterion change and then evaluated on fresh material.
- **What would not be legitimate.** Relaxing the probe or norm conditions merely because they bound.
- **Why not now.** The recalibration needs its own controls and review, and in attempt 2 relaxing the bound alone would not have passed the gate. *Not chosen now. It remains a candidate for a later design.*

**C. New material under a stricter balance screen.** This would author new words and require both questions near zero at the boundary. The current rule's eligible rate (11 of 48 families) does not estimate the yield of a stricter rule; that is unknown. So is the number of words needed. Authoring and screening would come before any history. *Not chosen. Untested, and its cost is unknown.*

**D. A natural history source with identical visible text.** This is the sprint plan's second induction kind: states produced by real context instead of an added direction.
- **The mechanism.** The model reads the prefix after a donor sentence that sets one sense. Every later token is then masked from that sentence: the neutral sentence, the clue and the question. Whatever history the prefix carries comes from a natural reading, and the text visible after the prefix is identical in both arms.
- **What it tests.** This differs from the pushes in kind: a whole natural state across all prefix positions and layers, not one direction at one position in a layer window. Whether it lingers less is unknown. Attempt 1's tilt sentences cannot answer that, because they stayed visible to the clue: the clue failed to set its sense (E4) after 37 of 96 tilted variants, against 2 of 48 original prefixes.
- **Engineering.** It is cheap. On a tiny random OLMo 3 model, an additive attention mask reproduced default attention exactly, under both eager and sdpa attention. Masking every later token from a context reproduced a context-free run at the shifted positions to within 2 × 10⁻⁶. That is a parity control, and it works; the broken control is a mask deliberately dropped, which the addendum's software checks include. Phase 1's replacement edits set one position's state to a donor mean, which is a different intervention.

  Natural garden paths with differing text, and same-text syntactic ambiguity with an independently qualified early parse, are also untested. The first gives up identical text, which reopens the observer problem. The second needs new material and a new parse readout on this checkpoint. Neither is chosen.

**E. An exploratory report probe on the existing, unvalidated histories.**
- **Why not.** The sprint plan admits Phase 3 only after a validation pass. On these histories, a report contrast could not support the intended causal claim, or the progression under this protocol. It cannot be told apart from the final-strength difference or from steering.
- **What it could show.** Something about the report interface's feasibility and its sensitivity to nuisances. The Phase 1 side test already shows that the 32B can report a change it can see. With its own generated first answer, its argmax was right in 26 of 32 histories (AUROC 0.96, chance 0.5), as with an authored answer (26 of 32, AUROC 0.95). That is a different task from a hidden history.
- *Not chosen; the protocol's gate stands.*

**F. Close the probe-first route on this checkpoint now.** Milestone 2 is recorded as not met: the history instrument failed to qualify. That is not evidence about introspection. The six validation families stay fresh, and the choice the sprint plan reserves passes to the owner.

## Recommendation

**Run option D once, as a bounded feasibility test. It is the route's second and last redesign. If it fails, close the route (F).**

Option D is genuinely different from the pushes, cheap, and testable with everything else unchanged. Either outcome is informative:
- **If natural states also fail,** the fixed masked-context candidates did not give the required coverage. That the convergence trade-off itself recurs may be claimed only if the results show it among early-opposite masked histories, under the rule addendum v3 fixes in advance.
- **If they pass,** milestone 2 can be validated on fresh families before 17 December.

The other options are either untested at higher cost (A, B, C) or cannot support the claim (E).

The specification is fixed here before any model reads a masked history. The details go into an addendum v3 that gets its own Codex review before freeze.
- **The question.** Do masked natural histories give opposite early readings at the boundary that converge within the unchanged 2-nat bound, often enough to pass the unchanged gate?
- **Only the induction changes.** Everything else stays as in v2:
  - the material and eligibility E1–E5;
  - the allocation: exploration cape A, sage A, tank B, sling A and dummy B; validation kiwi A, gag B, quarry A, cobbler B, crown B and conductor A;
  - the pair rule with its 2-nat bound and its probe calibration;
  - the selection rule;
  - the gate of 8 of 10 exploration pairs;
  - the validation bar of 10 of 12 pairs, with one in every family;
  - the dispositions;
  - the execution audit.
- **The arms.** The push arms become masked-context arms, one per sense, from the family's donor sentences. The candidates are the donor choices (two per sense) at the three probe layers.
- **Controls.**
  - **Known positive.** The donor left visible: E5 already requires those histories to read their own sense.
  - **Known null.** A sense-irrelevant sentence of matched length, masked the same way. It replaces the norm arm and must leave the boundary unresolved. *(Amended in revision 3: addendum v3 uses one fixed sentence of comparable length, 12 tokens against donors of 6–14. It is not matched to each donor in length or content, and the norm conditions test only that it does not resolve the boundary.)*
  - **Sham.** A context masked from every later token, including the prefix. It must equal the context-free reading at the same positions. The addendum states whether that equality is exact or within a stated tolerance, since shifted positions in BF16 may not reproduce bit for bit; measuring this is part of its checks.
  - **Broken control.** A mask that does not take effect must fail a software check.
- **Cost ceiling.** One session of about 40 minutes (about $1.50), plus at most one fault retry. That is $5 in all, within the approved sprint cap, through the orchestrator.
- **Stopping condition.**
  - **Gate fails:** the route closes as F; this is its second unsuccessful redesign.
  - **Gate passes:** validation runs in the same session under the frozen rules.
  - **Validation fails:** the route closes.
  - **Validation passes:** Phase 3 needs its own addendum. The report work may run past 17 December, which the owner may then extend or stop.

Three lessons carry forward whatever the outcome:
1. **The final-strength difference is a nuisance to measure, not H2's target.** H2 asks for activity representing the revision or its retained trace beyond the initial and final meaning, confidence and general intervention effects. A lingering difference in final comprehension margins is a competing explanation, and its relation to a revision-specific trace is unknown. The 2-nat bound limits two questions only, not all retained history. A future report design should measure the final-strength difference and control for it. That means a contrast between confirmation histories that differ in final strength, compared with the revision contrast over overlapping final strengths. It should sit alongside matched intervention effects, controls for retrieval of the early state and, eventually, selective manipulation of access to the history. The strength contrast alone is insufficient, because a manipulation of final strength may carry its own reporting cue.
2. **"Unresolved" is not "ambiguous".** In 4 of the 5 explored families, one comprehension question passes 5 nats at the boundary. Screens should report question offsets separately from ambiguity.
3. **Two families are not a pattern.** The Phase 1 pattern that motivated Phase 2 rested on pad and sage. It did not extend under the amended Phase 2 procedure. That procedure changed the boundary, the probe calibration and the norm rule, and it excluded pad.

## What this does not decide

- It does not change the project's aim, release held-out material, or decide between a write-up and a model-free reassessment after a closure. Those choices are the owner's.
- It does not claim that the 32B cannot be given verified histories. It claims that none of the tested push configurations met the required coverage on the explored families.

## Review

Codex criticised revision 1 and did not support closing on the stated grounds. Closing remained permissible as an opportunity-cost decision, but the argument added a requirement for a report readout by 17 December, claimed a root cause it had not shown, dismissed option D with a comparison that does not test it, and misread H2. Its findings and the repairs are in the [review record](reviews/sprint-route-reassessment-v1.md). Revision 2 adopts all nine and changes the recommendation from F to D-then-F.

## Revisions

- 1 (4 December 2026): draft, recommending F.
- 2 (4 December 2026): after Codex criticism. The case for F is narrowed to opportunity cost, and option D is specified as a bounded feasibility test and recommended, with F as its fallback.
- 3 (4 December 2026): after Codex's review of addendum v3. The tiny-model masking result is a parity control, not the broken control. What a failure of D shows is narrowed. The null sentence is fixed and of comparable length, not matched.
