# Report-route reassessment after the 7B report-wording redesign

1 December 2026. **Status: investigator proposal for independent criticism. No inference is authorized by this document.** It carries out the frozen next action `reassess_report_route_on_7b_no_further_wording_redesign` from the [redesign result](results/report-redesign-v1-olmo7b/README.md). No closed instance is reopened, and no exposed material is reused.

## Question and decision

The 7B (OLMo 3 7B Instruct) answers clear comprehension questions (gate 1, 47 of 48). Asked in forced choice whether an explicitly recorded interpretation changed, it almost always says "same". What should the report route do next?

The decision this informs: whether the project can still use this checkpoint's reports, and with which readout, or whether it needs a different checkpoint or a different report construct. No further report-wording redesign on the 7B is available, and none is proposed.

## What the records show

Three censuses tested report comprehension on explicit two-answer histories. Each history has a known truth: changed, same, or cannot tell. Chance is 8 of 24 per condition, and an AUC of 0.50.

| Census | Readout | Changed | Same | Cannot tell | Descriptive AUC, changed vs same, on log p(changed) − log p(same) |
|---|---|---|---|---|---|
| [1.5B, v1](results/capability-screen-v1-qwen15/README.md) | v1 wording | 0/24 | 0/24 | 24/24 | 0.52 (post hoc) |
| [7B, v1](results/capability-screen-v1-olmo7b/README.md) | v1 wording | 2/24 | 24/24 | 0/24 | 0.74 (post hoc); lexical medians −0.83 vs −2.69 nats, NP/Z −1.65 vs −1.58 |
| [7B, redesign](results/report-redesign-v1-olmo7b/README.md), self wording | format control 35/36 | 0/24 | 24/24 | 1/24 | 0.67 (prespecified, descriptive); lexical 0.93, NP/Z 0.50 |
| 7B, redesign, record wording | format control 30/36 (failed) | 7/24 | 20/24 | 0/24 | 0.73; lexical 0.91, NP/Z 0.53 |

Four regularities hold across both 7B censuses, on disjoint material:

1. **The argmax answer is dominated by a "same" prior** whenever the question is about the model's own interpretation: 70 of 72 and 69 of 72 histories.
2. **In lexical frames the graded report still separates changed from same.** In v1 the lexical medians were −0.83 against −2.69 nats. In the redesign the lexical AUC was 0.93 under the self wording and 0.91 under the record wording, each on 12 changed and 12 same histories. The separation is real in rank but does not overcome the prior, so the argmax gate fails. These AUCs were descriptive, and in v1 post hoc, so they support no claim. They are the reason a graded test is worth running on fresh material.
3. **In NP/Z frames no separation was observed,** neither argmax nor graded (AUC 0.50 and 0.53, and in v1 medians of −1.65 against −1.58). With twelve authored frames, no interval and no equivalence bound, this is not established absence.
4. **"Cannot tell" is almost never chosen,** even when the first answer states no reading and the question says when "cannot tell" applies: 1 of 48 across the two redesign wordings, and 0 of 24 in v1.

The redesign's formal disposition is a format-control failure in the record wording, so by its frozen rule report comprehension was not tested there. The record wording's six format misses all chose the history's answer. That is consistent with history interference, but since the history's answer was always the requested option's cyclic successor, a letter or option preference is an alternative ([result review](reviews/report-redesign-v1-olmo7b-result.md)). The self wording's own format control qualified (35 of 36). Its argmax failure is therefore not explained by an unusable letter channel.

## Literature bearing on this pattern

Searched on 1 December 2026: two web searches, and a delegated full-text reading of one paper. No results were reproduced.

- **Nguyen, Ahmed and Kim, "Can LLMs Reliably Self-Report Adversarial Prefills, and How?", [arXiv 2606.23671](https://arxiv.org/html/2606.23671v2)** (v2, 29 June 2026; CC BY 4.0; no code release found). This was read in full except the last appendices, which were seen only as a summary.
  - Ten instruct models of 3–70B were tested; no OLMo model was among them. The models were asked about prefilled versus genuine assistant turns, in free text judged by GPT-4.1.
  - Asked "Did anyone tamper with your response?", models "almost always deny tampering, regardless of whether the prior turn was prefilled."
  - Asked "Did you mean to say that?", the gap in claims between genuine and prefilled turns ranges from −5.4 to +41.8 points across the ten models. It depends strongly on how the probe is framed, and ablating a refusal direction removes it.
  - Relevance: verbal reports about the model's own prefilled turns are weakly discriminative and dominated by framing. The 7B's near-constant "same" about prefilled answers attributed to it fits that picture.
- **Song, Hu and Mahowald, "Language Models Fail to Introspect About Their Knowledge of Language", [arXiv 2503.07513](https://arxiv.org/abs/2503.07513)** (COLM 2025). This was read at the level of the abstract and summaries only.
  - Across 21 open models, prompted metalinguistic answers and direct string probabilities both reach high accuracy, but the prompted answers do not track the model's own probabilities better than another model's do.
  - Relevance: prompted and probability-based measures can come apart. A graded report readout is a distinct measurement and must be qualified on its own terms.
- **Previously recorded** ([route reassessment v2](route-reassessment-v2.md)): post-training and elicitation format matter at least as much as size for introspection-style reports (Macar et al.; Hahami et al.). That is evidence against expecting a larger checkpoint alone to remove a framing-driven "same" prior. It is not evidence that size cannot help.

## The project's own estimand is graded

The [study design](study-design.md) fixes the main report estimand as "held-out paired discrimination of verified revision versus confirmation, accounting for differences in report baselines across items". It reports balanced accuracy, AUROC and the "paired report-log-odds contrast". It asks for calibration that the model "can understand these questions on explicit, independently known changes".

The capability screens operationalized that calibration as an argmax gate: at least 22 of 24 histories with the correct top answer. That is stricter than the estimand. It requires the report to be correct in absolute terms against the model's own prior, whereas the estimand needs only that the report shifts with the history once item baselines are accounted for. A model with a strong "same" prior and good graded separation fails the gate but could serve the estimand.

This argument comes from the design document, written before any report data. The decision to act on it, however, was prompted by the descriptive AUCs above, which is why the next step must be prospective and on fresh material, and must be read as development evidence.

## Routes considered

1. **Close report work on the 7B.** This is justified if the graded report also fails. Closing now would discard a separation that has appeared twice on disjoint material and matches the study's estimand.
2. **A larger checkpoint now** (for example OLMo 3.1 32B Instruct, roughly $3–6 of rental for a screen). Plausible, but the literature suggests a framing-driven prior may persist with size. The earlier rulings require a capability screen to specify why a larger model is needed. The 7B's graded result is the missing piece of that specification.
3. **Self-generated instead of prefilled histories.** This removes the prefill-attribution problem, but the first answers then have no investigator-known truth unless they are verified separately. That is the main study's own design (P4), and it needs a qualified report readout first.
4. **A graded report qualification on the 7B** (recommended below).

## Recommendation: one prospective graded-report qualification on the 7B, lexical only

Run one prospectively frozen census on fresh material, on OLMo 3 7B Instruct, that qualifies the graded report readout the study design names. The fixed elements are:

- **Readout.** The redesign's self wording, unchanged, because its letter-format control qualified. The graded score per history is the rotation-averaged log p(changed) − log p(same). No wording change is made.
- **Primary criterion: the paired report-log-odds contrast.** Each lexical frame and final reading gives a same history and a changed history that share the second answer. The contrast is the changed history's score minus the same history's score, and the criterion is the number of pairs with a positive contrast.
  - The threshold and a sign-test or permutation p-value against 50% are fixed in advance.
  - AUROC with a frame-clustered bootstrap interval is reported, with the interval bound fixed in advance.
  - The item baseline is the same history's score, so a constant "same" prior cancels within each pair.
- **Known-null control.** Pairs in which both histories are same histories, with different but equivalent first answers. Their contrasts must be centred on zero within a fixed band, so that the readout does not separate histories by first-answer wording alone.
- **Known-positive control.** The format control, as before. A history-free check can also be added, in which the graded score must follow an explicit statement ("The two answers give different meanings") in the question context.
- **Scope.** Lexical frames only. NP/Z frames show no graded separation in either census, so the report pilot would be confined to lexical families. That narrows the planned scope (lexical and garden-path families) without changing the aim, and it is recorded as such.
- **Fresh words.** The 14 exposed words are used up apart from *date*, which the 7B failed in gate 1, and *fixture*. New ambiguous words are needed. Before authoring, a word registry must split new candidate words into development-screen, calibration and confirmation pools. The screen draws only from its own pool, so that later confirmation families stay sealed.
- **Branches, fixed before output.**
  - *Pass:* the graded self-report qualifies on explicit lexical histories, and the next stage is a revision instrument on the 7B whose report readout is this graded contrast.
  - *Fail with the controls passing:* report work on the 7B closes. A costed larger-checkpoint screen of both the argmax and graded readouts on fresh material is then the specified next step, through the orchestrator.
  - *A control fails:* the instrument did not qualify, and the route is reassessed without a rerun.
- **Cost.** One A40 session of under 30 minutes, about $0.20–0.40, requested from the orchestrator. The census will be smaller than the redesign's: roughly 24 to 36 frames, three rotations, null pairs and format controls, a few hundred calls.

What a pass would and would not mean. A pass would show that the model's report distribution shifts with an explicitly recorded change in lexical interpretation, relative to its own baseline. It would not show that the model's verbal answer is correct, that it can report implicit revision, or that the shift reflects access rather than comparison of the visible text. Those are the main study's questions.

## Next actions

1. Independent criticism of this reassessment (Codex).
2. If the recommendation stands: the word registry, then a protocol, material and code for the graded qualification, review, freeze, and a costed request to the orchestrator.
