# Review: sprint route reassessment after Phase 2 attempt 2

4 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions. It reviewed revision 1 of [the reassessment](../sprint-route-reassessment-v1.md) at commit `2476336` and checked the post hoc figures in Node against the raw exploration ledger. Its output is reproduced verbatim below.

Verdict: "does not support" the recommendation (close now) on its stated grounds. There were four high, four moderate and one low finding. Closing was judged permissible as an opportunity-cost decision. All nine findings are adopted in revision 2, which changes the recommendation.

## Prompt

```
You are an independent critic for a research repository at d:/introspective-correlates. Read AGENTS.md first for the research-conduct rules. Do not modify, create or delete any file in the repository or in D:/ic-data; write your whole answer as your final message.

Repository commit: 2476336 (clean). Object of review: docs/sprint-route-reassessment-v1.md (revision 1, draft), a model-free reassessment written after sprint Phase 2 attempt 2 failed its exploration gate. Context to read:
- docs/sprint-probe-first-v1.md (the sprint plan: question, stop rule of 17 December 2026, phases, authority);
- docs/study-design.md (milestones, H1/H2/H0) and docs/novelty-challenge.md;
- docs/sprint-phase2-v1.md and docs/sprint-phase2-v2.md (the frozen Phase 2 protocol and its amendment);
- docs/results/sprint-probe-first-v1/exploration-log.md (Phase 1), docs/results/sprint-phase2-v1/README.md (attempt 1) and docs/results/sprint-phase2-v2/README.md (attempt 2);
- docs/reviews/sprint-phase2-v2-result.md (the independent result review of attempt 2, with the investigator's repairs);
- docs/results/olmo32-screen-v1/README.md (the 32B report-readout screen);
- the last entries of docs/decisions.md, and docs/plan.md's sprint paragraph.
Raw evidence for attempt 2 is in D:/ic-data/sprint-s3/ (session/explore.jsonl, session/screen-decision.json, selection.json); the descriptive script is pilot/sprint/phase2/describe_explore.py (it computes the reassessment's post hoc figures; its output is docs/results/sprint-phase2-v2/derived/explore-description.json and D:/ic-data/sprint-s3-derived/). The pinned Python may not run in your sandbox; check figures another way (for example node) where you can, and say what you could not check.

Questions:
1. Facts. Is every factual and numerical statement in the reassessment correct and fairly characterised, including the post hoc figures (final margins towards the clue's sense; 6 of 10 with the convergence condition removed; the clean boundary margins; the Phase 1 coverage; the tilt-variant E4 counts)?
2. Options. Is each option (A-F) fairly weighed against the evidence? Is any genuinely different route that could meet milestone 2 on this checkpoint before 17 December missed or dismissed too quickly? Are any of the stated reasons against an option wrong, or circular (for example, the claim that a push leaving no trace would leave no history)?
3. Recommendation. Is closing the probe-first route now (option F) justified, or premature given that the stop rule allows until 17 December and the two-redesign rule allows one more redesign? Would a different action be more informative for the same cost? Does the recommendation respect the project's rules on tuning, criterion changes, fresh material and owner authority?
4. Lessons. Are the three lessons supported, proportionate and correctly related to the study design (in particular the reading of H2's "retained trace" and the proposed final-strength control)?
5. Anything overstated, understated or missing.

Report: a verdict line ("supports", "supports with changes" or "does not support" the recommendation), then findings ranked by severity with file and line, each with a concrete repair.
```

## Codex output

**does not support**

The failed gate is real: **2/10 exploration pairs qualified versus 8/10 required**, with no meaningful chance rate for this compound criterion. The new numerical summaries reproduce. However, the reassessment does not yet justify its stronger conclusion that closing now discards no live option. Closing remains a permissible opportunity-cost decision; neither the deadline nor the redesign rule requires another experiment.

Findings, ranked by severity:

1. **High — The recommendation adds a success requirement to the stop rule.**  
   [Reassessment:10](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:10), [96](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:96), [108](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:108).

   The sprint’s explicit stopping condition is **no validated history configuration by 17 December**. Its schedule anticipates Phase 3 by then, but the stop rule does not additionally require a qualified report readout by that date. The reassessment uses that extra requirement to reject alternatives.

   Thirteen days and approximately **$32.09 of $40** remain. Earlier screening and exploration sessions cost approximately $0.97 and $1.34. Those measurements do not establish that engineering another route is worthwhile, but they undermine an unsupported assertion of calendar infeasibility.

   **Repair:** Separate the deadline for history validation from the desired report schedule. Replace “cannot reach both” and “without discarding a live option” with a stated opportunity-cost judgment, or provide an explicit work estimate for the strongest remaining alternative. The first unsuccessful redesign permits further consideration; it neither mandates another redesign nor establishes exhaustion.

2. **High — The “root cause” argument conflates a comprehension-margin difference with all report-accessible history.**  
   [Reassessment:78](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:78).

   The harness does run without a cache, and attention provides a path from edited prefix positions into subsequent computation. That establishes a possible propagation path, not the cause of the measured trade-off.

   Identical *complete report-accessible states* would indeed preclude different deterministic reports. But matching two comprehension margins does not imply identical states. Early-state information could remain at prefix positions or in other representational dimensions while final comprehension matches. A later report can also retrieve historical information differently from a comprehension question.

   **Repair:** Replace “The root cause” with “A possible propagation path.” State explicitly that the experiments have not shown that reducing final-margin differences necessarily destroys report-accessible history. Cache/non-cache equivalence for an otherwise identical computation does not establish equivalence between different interventions.

3. **High — Option D is dismissed using a comparison that does not test it; option A’s coverage is also overstretched.**  
   [Reassessment:69](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:69), [91](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:91).

   The tilt figures are correct: **37/96 tilted prefix variants failed E4, versus 2/48 original variants**. But those runs retained the biasing sentence. They do not test a transplant that removes its entries while retaining context-conditioned prefix states. Such a transplant could still fail, and introduces positional and distributional complications, but the cited comparison cannot establish its failure.

   Likewise, Phase 1 extensively searched residual-stream edits over layers and strengths. It did not establish equivalent coverage of positions, attention heads, or key/value-specific interventions.

   The options also omit **same-text syntactic ambiguity with an independently qualified early parse**, which the novelty challenge explicitly retains as a route. Differing-text garden paths are not its only implementation.

   **Repair:** Describe these alternatives as untested, with engineering and calibration costs, rather than experimentally excluded. Compare the strongest one against F using a bounded feasibility specification: fixed question, positive/null/broken controls, unchanged comprehension criterion initially, an open-material gate, cost ceiling and stopping condition. No alternative is demonstrated here to succeed before 17 December; equally, their infeasibility is not demonstrated.

4. **High — Lesson 1 misreads H2’s “retained trace.”**  
   [Reassessment:111](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:111).

   H2 requires activity representing revision or its trace **beyond initial/final meaning, confidence, surprisal and general intervention effects**. A lingering final-margin difference is presently a competing explanation, not an identified instance of H2’s target.

   Moreover, the frozen protocol expressly says the 2-nat bound constrains two comprehension questions, **not the internal trace generally**. It does not require all lingering information to vanish.

   The proposed confirmation-history strength control is useful, but insufficient by itself. Its interpretation requires overlap with revision histories in final strength and relevant nuisance variables; otherwise adjustment extrapolates. A final-strength manipulation may also introduce its own reporting cue.

   **Repair:** Say that final-margin persistence is a measured nuisance whose relationship to revision-specific traces remains unknown. Retain the proposed control as one component, alongside matched intervention effects, early-state retrieval controls and, eventually, selective manipulation of historical access.

5. **Moderate — Option B incorrectly treats prospective criterion revision as categorically forbidden tuning.**  
   [Reassessment:81](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:81).

   The descriptive result is correct: removing convergence alone raises the best score only to **6/10**, still below **8/10**. Thus changing that bound alone cannot rescue this completed attempt.

   But the conduct rules permit a scientifically motivated criterion change if recorded and evaluated on fresh material. They forbid using the changed criterion to rehabilitate the results that motivated it. Also, the present omission analysis does not prove that every future design would need the probe or norm control relaxed.

   **Repair:** Reject retrospective rescue explicitly. Distinguish it from prospective recalibration using known-positive, known-null and broken controls followed by fresh evaluation. Do not relax probe or norm criteria merely because they bind. Any proposal would require a reviewed amendment and an explicit exposure/allocation policy.

6. **Moderate — The final-margin statistics are numerically correct but the arm labels imply verified histories.**  
   [Reassessment:35](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:35).

   I independently reconstructed:

   | Quantity | Reconstructed value |
   |---|---:|
   | Question readings per arm | 240 |
   | Median clean margin toward clue | 10.999999824 nats |
   | Median opposing-push margin | 9.437499902 nats |
   | Median supporting-push margin | 12.281250129 nats |
   | Opposing push below clean | 221/240 |
   | Supporting push above clean | 226/240 |
   | Median relative gap, positive-margin subset | 23.391%, 238 readings |

   These aggregate all configurations, including unsuccessful early inductions. Only **72/120 configuration–family–clue cells** had opposite early behavioural readings. Consequently, “revision arm” and “confirmation arm” are assignment labels here, not verified classifications throughout.

   Decisive forced-choice margins also do not establish that lingering rejected content is absent, or that the measured difference is exclusively confidence.

   **Repair:** Use “push against/toward the clue,” mark these as assignment-defined arms, and provide a supplementary breakdown by verified early status. Say “decisive on these two comprehension questions.” Explicitly note repeated clean readings and dependence across configurations and clues.

7. **Moderate — Options C and E contain unsupported categorical claims.**  
   [Reassessment:85](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:85), [98](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:98).

   **C:** The approximately 23% rate is **11/48 families under the existing eligibility rule**. It does not estimate yield under a stricter two-question balance rule. “Well over 100 new words” lacks a stated target and derivation. None of the five explored families is balanced within ±0.35 nats on both questions, so these histories cannot directly test whether genuinely balanced prefixes help. The balance hypothesis is unsupported here, rather than disproved.

   **E:** An exploratory report result could inform report-interface feasibility or nuisance sensitivity, although it could not establish introspection or satisfy the current Phase 3 gate. The Phase 1 side test also supplies relevant positive capability evidence: self and authored histories each scored **26/32**, with underlying AUROCs approximately 0.96. Visible histories remain a different task.

   **Repair:** Replace C’s numerical and timing assertions with an explicit estimate or acknowledged uncertainty. For E, retain the current authorization boundary—no report experiment under the existing gate—but replace “could not change any decision” with “could not support the intended causal claim or progression under this protocol.”

8. **Moderate — Lesson 3 repeats an overgeneralization already repaired in the result review.**  
   [Reassessment:113](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:113), also [118](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:118).

   “It did not generalise” omits that Phase 2 changed the boundary, clue trajectory, probe calibration and norm rule. Pad was excluded; sage reproduced at ×1 and ×1.5. Sling’s two converged pairs at ×1 were rejected by the stricter norm control.

   **Repair:** Restore the result record’s wording: “The high-coverage pattern did not extend under the amended Phase 2 procedure.” At line 118, say that **none of the tested configurations met the required coverage on the explored families**, rather than that the intervention family “cannot” meet the criteria.

9. **Low — Historical coverage, uncertainty and literature analogy need qualification.**  
   [Reassessment:17](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:17), [43](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:43), [71](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:71), [112](/D:/introspective-correlates/docs/sprint-route-reassessment-v1.md:112).

   The Phase 1 coverage matches its log, but consisted of discrete windows and layers, exploratory behavioural scoring and a simulated titration—not one frozen full-rule census. Specify window starts **0, 4, 8, 12, 16** and single layers **2, 6, 10, 14, 18, 22**. Qualify “the readouts are calibrated” with the probe’s modest baseline advantage and uncertain transfer to intervention states.

   Lesson 2 is supported as a warning about operational definitions. However, clean question disagreement does not distinguish wording offsets from other contextual/readout effects; “often” should include a denominator.

   The literature comparison is reasonable as an analogy. Li et al. measured continued endorsement of rejected propositions, and Christianson et al. studied partial reanalysis; neither establishes that this sprint’s margin attenuation measures the same mechanism. [Li et al.](https://arxiv.org/html/2405.16042v1), [Christianson et al. abstract](https://pubmed.ncbi.nlm.nih.gov/11368528/).

   **Repair:** Distinguish analogy from mechanistic identification. State that correlations are descriptive, have a zero association reference, and provide no population uncertainty estimate from these five selected families.

I verified the clean snapshot at **2476336**, changed no files, and checked the new figures using Node against the raw exploration ledger, calibration records and screen ledger. The omission maxima **6/10, 5/10, 3/10 and 5/10**, boundary table, **118/120** final-sense count, **15/72** convergence count, and Spearman values **0.648585 overall; 0.582391–0.906716 within families** reproduce. The repository and external derived JSON copies are byte-identical.

The pinned Python failed because its base interpreter was unavailable. I did not rerun model inference, the complete execution adjudicator, or Phase 1’s raw-ledger analyses; Phase 1 coverage was checked against its retained log. Budget figures rely on the recorded cost accounting. Preserving validation material and recording a failed manipulation qualification—not a negative introspection result—are appropriate.
## Investigator's answers

All nine findings are accepted and repaired in revision 2.

1. **The stop rule (high).** Accepted. The rule concerns history validation by 17 December only, and the added requirement for a report readout is withdrawn. The decision is now framed as the second redesign against closure, with closure permissible as an opportunity-cost choice. Measured session costs ($0.97 and $1.34) are stated.
2. **"Root cause" (high).** Accepted. It now reads as a possible propagation path. The text says that matching two comprehension margins does not imply identical states, and that nothing here shows that reducing final-margin differences destroys history a report could access.
3. **Options D and A, and the missing syntactic route (high).** Accepted.
   - The tilt comparison is kept only as context: the tilt sentences stayed visible to the clue, so they do not test a masked transplant. Option D is described as untested and given a bounded feasibility specification: fixed question, controls, unchanged criteria, open-material gate, cost ceiling and stopping condition.
   - One software-only fact was added. A custom additive attention mask works in the pinned transformers 4.57.6 OLMo 3 code on a tiny random model, under both eager and sdpa attention. It reproduces default attention exactly, and masking a context from every later token reproduces a context-free run at the shifted positions to within 2 × 10⁻⁶.
   - Option A's coverage is narrowed: no position, head, or key-specific or value-specific edits were tried.
   - Same-text syntactic ambiguity with a qualified early parse is added as untested and not chosen.

   Revision 2 recommends D, once, as the route's second and last redesign, with F if it fails.
4. **H2 (high).** Accepted. Lesson 1 now calls the final-strength difference a nuisance and a competing explanation whose relation to a revision-specific trace is unknown. It notes that the 2-nat bound limits two questions only, and places the strength contrast among the other controls Codex names. Overlap in final strength is required, and the possibility that a strength manipulation carries its own reporting cue is noted.
5. **Option B (moderate).** Accepted. Retrospective rescue is ruled out, prospective recalibration with controls and fresh evaluation is distinguished from it, and relaxing the probe or norm conditions merely because they bind is excluded.
6. **Arm labels (moderate).** Accepted. The arms are now "pushed against / towards the clue", marked as assignments, with 72 of 120 verified and repeated clean readings noted. "Decisive" is qualified to the two comprehension questions.

   A breakdown by verified early status was not added. The reassessment no longer leans on these margins for its recommendation; they are context for lesson 1.
7. **Options C and E (moderate).** Accepted. C's yield and word count are now stated as unknown; the 11-of-48 rate under the current rule is not an estimate for a stricter one. E's verdict is reworded as Codex suggests, and the side test's capability evidence (26 of 32, AUROC 0.96 and 0.95) is cited.
8. **Lesson 3 (moderate).** Accepted. The wording now matches the repaired result record. The closing statement now says "none of the tested push configurations met the required coverage on the explored families".
9. **Qualifications (low).** Accepted:
   - Phase 1's discrete windows and layers are listed, and it is described as exploratory scoring;
   - the probe's modest baseline advantage is stated;
   - "often" in lesson 2 now has its denominator (4 of 5);
   - the literature is called an analogy, not a mechanism;
   - the correlations are marked descriptive, with no population uncertainty.

Revision 2 has not been re-reviewed. The addendum v3 that implements option D gets its own Codex review before freeze, and that review can also check revision 2's repairs.
