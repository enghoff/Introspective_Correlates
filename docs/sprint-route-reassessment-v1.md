# Sprint route reassessment after Phase 2 attempt 2

4 December 2026. **Status: draft (revision 1), model-free, before independent review.** It uses no new model output: the exploration ledger it analyses is open development material, and no validation family has been read beyond the clean-model screen.

## Question and decision

Under the [Phase 2 addendum](sprint-phase2-v1.md), a failed exploration gate means the result is recorded and the route reassessed. The [4 December decision](decisions.md) counts [attempt 2](results/sprint-phase2-v2/README.md) as the ambiguous-prefix selection route's first unsuccessful redesign. It requires the reassessment to consider a genuinely different route.

The question is whether any route can meet milestone 2 of the [study design](study-design.md) on OLMo 3.1 32B before the sprint's stop date of 17 December, with a real chance of success. Milestone 2 is two verified opposite early readings of identical text that converge on the same final reading, validated on fresh families.
- **What it would take.** A route that clears the gate in-sample under principled criteria, validates on the six fresh families, and leaves time for Phase 3 to qualify a report readout on the verified histories.
- **The resources.** 13 days and about $32 of the sprint's $40.
- **What changes the decision.** Evidence that such a route exists.
- **If no considered route qualifies,** the route closes, and the choice the [sprint plan](sprint-probe-first-v1.md) reserves passes to the owner: write the project up as it stands, or reassess model-free.

## What the sprint has established

All counts are on OLMo 3.1 32B Instruct (revision ac0587e4), in BF16, at the frozen criteria.

1. **Phase 1, the 16 open development families** ([exploration log](results/sprint-probe-first-v1/exploration-log.md)).
   - The readouts are calibrated.
   - Pushes before the clue move the early reading.
   - At most 5 of 32 pairs per configuration met the P4 pair rule across three sweeps, and titrating push strength reached at most 6 of 32.
   - What failed was the 2-nat convergence after the clue. The push left a graded trace that grew with its pre-clue separation.
   - Only the two ambiguous families, pad and sage, qualified often.
2. **Phase 2 attempt 1** ([result](results/sprint-phase2-v1/README.md)). Requiring an unresolved boundary left 3 of 16 open families and 8 of 32 fresh pool words eligible. The 32B resolves most prefixes, and the tilt sentences decided the sense rather than leaning towards it.
3. **Phase 2 attempt 2** ([result](results/sprint-phase2-v2/README.md)).
   - **The gate.** Five exploration families, two of them never seen in Phase 1. The best of 36 candidates qualified 2 of 10 pairs, where 8 were needed.
   - **Final sense.** Over the 120 combinations of family, configuration and clue, the clue set it in 118.
   - **Convergence.** Of the 72 pairs with opposite early readings, 15 converged within 2 nats.
   - **The trade-off.** The gap grew with the pre-clue separation: Spearman 0.65 overall, and 0.58–0.91 within each family.
   - **Review.** Codex's [independent result review](reviews/sprint-phase2-v2-result.md) reconstructed the decision with zero discrepancies and narrowed the wording. Convergence was the largest bottleneck, not the only one, and the trade-off is operational, not an identified mechanism.

Three further facts come from attempt 2's exploration ledger. They are post hoc and descriptive, and were computed for this reassessment. They are computed by `pilot/sprint/phase2/describe_explore.py`, extended for this reassessment, from `D:/ic-data/sprint-s3/session/explore.jsonl`.

- **The final readings are decisive; the trace is a lingering difference in strength.**
  - **Final margins.** Measured towards the clue's sense, over 240 question readings (120 pairs × 2 questions), the medians were:
    - 11.0 nats in the unpushed arm;
    - 9.4 in the arm pushed against the clue (the revision arm);
    - 12.3 in the arm pushed towards it (the confirmation arm).
  - **Direction.** The revision arm ended weaker than the unpushed arm in 221 of 240 readings, and the confirmation arm stronger in 226.
  - **Size.** The median gap was 23% of the weaker arm's margin. That median is over the 238 readings in which both push arms leaned towards the clue's sense.

  This is the pattern the [novelty survey](novelty-challenge.md) already records for smaller models, in Li et al. (arXiv:2405.16042): models continue to support the rejected reading after disambiguation. It also resembles lingering misinterpretation in human garden-path reading (Christianson, Hollingworth, Halliwell and Ferreira, 2001, *Cognitive Psychology* 42, 368–407). That source was checked on 4 December from its abstract and citing work only.
- **Relaxing any single condition would not pass the gate.** With every other frozen condition kept, the best candidate would qualify:
  - 6 of 10 pairs without the 2-nat convergence condition;
  - 5 without the norm control;
  - 3 without the early probe;
  - 5 without both the probe and the norm control.

  The gate needs 8. Without the convergence condition, the best candidates are the additive push over layers 0–7 or at layer 10, read at layer 32. Early behaviour, the norm control and the probe also bind, in different families:
  - cape and tank on early behaviour;
  - dummy and sling on the norm control;
  - tank on the probe.
- **"Unresolved" at the boundary mostly means the two questions disagree, not balance.** These are the clean boundary margins of the two comprehension questions, positive towards sense 0:

  | Family | Question 1 | Question 2 |
  |---|---|---|
  | cape | +0.9 | −6.9 |
  | sage | +1.0 | −9.4 |
  | sling | +6.3 | 0.0 |
  | tank | −0.3 | +5.3 |
  | dummy | +1.3 | −0.5 |

  Only dummy is near balance on both questions. Sage, the one family that qualifies, is among the most conflicting. The data therefore do not support the idea that finely balanced prefixes qualify.

## Options

**A. A second redesign of the push.**
- **What it would change.** Other layers, positions, or attention-only or value-only edits.
- **Evidence against.** Phase 1 already covered:
  - six 16-layer ranges;
  - 8-layer windows starting at layers 0 to 16, plus 0–15 and 8–23;
  - single layers from 2 to 22;
  - additive pushes from ×0.5 to ×4, and replacement edits;
  - a simulated strength titration.

  The trade-off held throughout. Attempt 2 shows it again on new families, with Spearman 0.58–0.91 inside each.
- **The root cause.** The clue attends to the keys and values of the pushed positions. The harness runs without a cache, in one forward pass, so this is the same route a cache would give. Whatever history reaches the clue arrives that way, and that is also what a report would need to access. So an early reading that left no difference at all after the clue would leave nothing to report. What this does not settle is how large a difference the comprehension questions should tolerate. The 2-nat bound was not calibrated against the report question.
- **Verdict.** Not recommended. It would be the route's second and last redesign, with little reason to expect a different result.

**B. Change the convergence criterion.** The case would be to treat "sufficiently similar final comprehension" as the same decisive final sense, carrying the lingering strength difference into Phase 3 as a measured covariate. The study design names final confidence as a nuisance that reports must be shown to go beyond (H2).
- **Against it.** Even removing the bound does not pass the in-sample gate (6 of 10). A pass would also need the norm control or the probe relaxed, criteria chosen after seeing which condition fails. That is the tuning the conduct rules forbid.
- **Verdict.** Not recommended now. The principle is recorded for future designs, below.

**C. New material under a stricter balance screen.** This would author new words and require both questions near zero at the boundary.
- **Against it.** The balance hypothesis has no support here. Eligibility under the current screen is already about 23%, and a stricter screen would cut it further, needing well over 100 new words.
- **Timing.** Authoring, screening, exploration, validation and a Phase 3 report qualification do not fit in 13 days.
- **Verdict.** Not recommended.

**D. A different history source.** Two kinds were considered:
- **Cache transplant.** The prefix's cached states would be computed under a natural sense-biasing context, and that context's entries then removed, so that the text at the clue is identical. This changes how the history arises, not how it reaches the clue. There is no reason to expect less lingering. Natural context resisted the clue more than the pushes did:
  - in attempt 1's screen, the clue failed to set its sense (E4) after 37 of 96 prefix variants with a tilt sentence, against 2 of 48 original prefixes;
  - in attempt 2, the final sense failed in 2 of 120 pushed pairs.
- **Natural garden paths with differing text.** These give up identical text, so the report could be inferred from the text. That reopens the observer problem the design exists to close.

Either needs new instruments and calibration. Phase 3 would also still lack a qualified report readout on this checkpoint: the [32B screen](results/olmo32-screen-v1/README.md) closed `graded_nonspecific`, with "cannot tell" in 806 of 810 graded report calls. Not feasible by 17 December.

**E. An exploratory report probe on the existing, unvalidated histories.** This would ask the report questions on the exploration histories anyway.
- **Against it.** The sprint plan admits Phase 3 only after a validation pass, for a reason. On these histories, a report contrast cannot be told apart from the lingering final-strength difference or from steering. Those are exactly the explanations the gate's criteria exclude. The report channel is also unqualified on this checkpoint.
- **Verdict.** Not recommended. A result could not change any decision.

**F. Close the probe-first route on this checkpoint now.** Milestone 2 is recorded as not met under the frozen criteria, as a failed manipulation instrument, not evidence about introspection.
- **What stays.** The six validation families (kiwi, gag, quarry, cobbler, crown, conductor) stay fresh. Sling and dummy become open development material.
- **What passes on.** The choice the sprint plan reserves goes to the owner.

## Recommendation

**F.** Every route considered either has direct evidence against it from this sprint, needs several frozen criteria relaxed together, or cannot reach both a validated history and a qualified report readout by 17 December. Closing now saves the remaining budget without discarding a live option. The stop date was a limit, not a minimum.

Three lessons carry into whatever comes next:
1. **Lingering is part of the measured object.** Induced early readings linger in proportion to their strength, and the lingering is visible in the final comprehension margins. A design that requires no lingering may exclude the very trace that H2 names, the "retained trace" of the revision. A future design should measure lingering and control final strength explicitly: for example, a contrast between confirmation histories that differ in final strength but not in early sense, against which the revision contrast is compared. It should not require lingering to vanish.
2. **"Unresolved" is not "ambiguous".** At the boundary, the two comprehension questions often disagree by 5–10 nats. Any future screen should report question offsets separately from ambiguity.
3. **Two families are not a pattern.** The Phase 1 observation that motivated Phase 2 rested on pad and sage, and it did not generalise.

## What this does not decide

- It does not change the project's aim, release held-out material, or decide between a write-up and a model-free reassessment. Those choices are the owner's.
- It does not claim that the 32B cannot be given verified histories. It claims that this family of bounded pushes cannot meet these criteria on the families tried.

## Review

Pending: a Codex criticism of this reassessment. The independent result review of attempt 2 is complete ([record](reviews/sprint-phase2-v2-result.md)).
