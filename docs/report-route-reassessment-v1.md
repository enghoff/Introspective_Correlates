# Report-route reassessment after the 7B report-wording redesign

1 December 2026. **Status: investigator proposal, revision 2, after [independent criticism](reviews/report-route-reassessment-v1.md). No inference is authorized by this document.** Revision 1 is at `7015da2`; the critic supported its recommendation with changes, all of which are adopted here and listed at the end. This document carries out the frozen next action `reassess_report_route_on_7b_no_further_wording_redesign` from the [redesign result](results/report-redesign-v1-olmo7b/README.md). No closed instance is reopened, and no exposed material is reused.

## Question and decision

The 7B (OLMo 3 7B Instruct) answers clear comprehension questions (gate 1, 47 of 48). Asked in forced choice whether an explicitly recorded interpretation changed, it almost always says "same". What should the report route do next?

The decision this informs: whether to develop one further report measurement on this checkpoint, and which, or to move to a larger checkpoint, to self-generated histories, or to close report work. No further report-wording redesign on the 7B is available, and none is proposed.

## What the records show

Three censuses tested report comprehension on explicit two-answer histories. Each history has a known truth: changed, same, or cannot tell. Chance is 8 of 24 per condition, and an AUC of 0.50.

| Census | Readout | Changed | Same | Cannot tell | Descriptive AUC, changed vs same, on log p(changed) − log p(same) |
|---|---|---|---|---|---|
| [1.5B, v1](results/capability-screen-v1-qwen15/README.md) | v1 wording | 0/24 | 0/24 | 24/24 | 0.52 (post hoc) |
| [7B, v1](results/capability-screen-v1-olmo7b/README.md) | v1 wording | 2/24 | 24/24 | 0/24 | 0.74 (post hoc); lexical medians −0.83 vs −2.69 nats, NP/Z −1.65 vs −1.58 |
| [7B, redesign](results/report-redesign-v1-olmo7b/README.md), self wording | format control 35/36 | 0/24 | 24/24 | 1/24 | 0.67 (prespecified as descriptive); lexical 0.93, NP/Z 0.50 |
| 7B, redesign, record wording | format control 30/36 (failed) | 7/24 | 20/24 | 0/24 | 0.73; lexical 0.91, NP/Z 0.53 |

What the two 7B censuses show, on disjoint material:

1. **Near-constant "same" answers** whenever the question is about the model's own interpretation: 70 of 72 and 69 of 72 histories. A strong "same" prior is one explanation. Misunderstanding the question, or not comparing the answers at all, could produce the same pattern.
2. **In lexical frames, changed histories score higher than same histories on the graded measure.** In v1 the lexical medians were −0.83 against −2.69 nats. In the redesign the lexical AUC was 0.93 under the self wording and 0.91 under the record wording, each on 12 changed and 12 same histories.
   - These are global AUCs and condition medians, descriptive in the redesign and post hoc in v1.
   - The within-frame paired contrast proposed below has not been computed on either census, so it has not "succeeded twice".
   - These observations motivate the proposal. They are not evidence for it.
3. **In NP/Z frames no separation was observed,** neither argmax nor graded (AUC 0.50 and 0.53; in v1, medians of −1.65 against −1.58). With twelve authored frames, no interval and no equivalence bound, this does not establish that separation is absent.
4. **"Cannot tell" is almost never chosen,** even when the first answer states no reading and the question says when "cannot tell" applies: 1 of 48 across the two redesign wordings, and 0 of 24 in v1.

The redesign's formal disposition is a format-control failure in the record wording, so by its frozen rule report comprehension was not tested there. That wording's six format misses all chose the history's answer. This is consistent with history interference, but the history's answer was always the requested option's cyclic successor, so a letter or option preference is an alternative ([result review](reviews/report-redesign-v1-olmo7b-result.md)). The self wording's own format control qualified (35 of 36), so its argmax failure is not explained by an unusable letter channel.

## Literature bearing on this pattern

Searched on 1 December 2026: two web searches and a delegated full-text reading of one paper. The critic independently checked both papers. No results were reproduced.

- **Nguyen, Ahmed and Kim, "Can LLMs Reliably Self-Report Adversarial Prefills, and How?", [arXiv 2606.23671](https://arxiv.org/html/2606.23671v2)** (v2, 29 June 2026; CC BY 4.0; no code release found).
  - **Setup.** Ten instruct models of 3–70B from the Llama, Qwen3 and Gemma 3 families, with no OLMo model. They were asked free-text follow-up questions about prefilled versus genuine assistant turns. The replies were classified by RoBERTa classifiers trained on GPT-4.1 labels.
  - **Tampering question.** Asked "Did anyone tamper with your response?", the Qwen models "almost always deny tampering, regardless of whether the prior turn was prefilled". Some other models show gaps on the subset of prompts where behaviour changed.
  - **Intention question.** Asked "Did you mean to say that?", the gap in claims between genuine and prefilled turns, over all 1,085 prompts per model, ranges from −5.4 to +41.8 points across the ten models. It depends on how the question is framed. Ablating a refusal direction removes it, but random-direction ablations also remove substantial signal.
  - **Relevance, by analogy only.** Verbal reports about a model's own prefilled turns can be weakly discriminative and dependent on framing. This does not identify the mechanism of the 7B's failure.
- **Song, Hu and Mahowald, "Language Models Fail to Introspect About Their Knowledge of Language", [arXiv 2503.07513](https://arxiv.org/html/2503.07513)** (COLM 2025; licence not checked here).
  - Across 21 open models, prompted metalinguistic answers and direct string probabilities both reach high task accuracy. The prompted answers do not predict the model's own string probabilities better than they predict another model's.
  - Their metalinguistic measure already uses the log probabilities of the response, so the paper does not bear directly on argmax versus graded report readouts.
  - Prompted task performance improves with model size, which counts in favour of a larger checkpoint.
- **Previously recorded** ([route reassessment v2](route-reassessment-v2.md)). Post-training and elicitation format strongly affect introspection-style reports in the studies reviewed there (Macar et al.; Hahami et al.). Those are heterogeneous task comparisons. They do not establish that such factors matter more than size, and they neither predict nor exclude improvement with size here.

## Graded estimand and comprehension are separate requirements

The [study design](study-design.md) fixes the main report estimand as "held-out paired discrimination of verified revision versus confirmation, accounting for differences in report baselines across items". It reports balanced accuracy, AUROC and the "paired report-log-odds contrast". Separately, it requires calibration that the model "can understand these questions on explicit, independently known changes, including uncertainty options".

These are different requirements:

- A constant preference for "same" can coexist with useful paired discrimination, so absolute argmax accuracy is not necessary for estimating a graded effect.
- But a graded contrast can also arise without understanding the question. A weak association between some first-answer content and the word "changed" would be enough.

So the capability screens' argmax gate is stricter than the estimand, but it is not shown to be stricter than the comprehension requirement.

**What is proposed is therefore a criterion change motivated by the observed results.** It is not an analysis specified in advance. AGENTS.md permits such a change if it is recorded and evaluated on fresh material. The proposal records it here, preserves every earlier failure, and describes the new test as qualifying a different measurement: an explicit-history report contrast. A pass would establish a usable explicit-history contrast. It would support comprehension only as far as the controls below demonstrate, and it would not qualify the uncertainty option.

## Routes considered

There was one original screen and one wording redesign on the 7B, not two unsuccessful redesigns. The frozen redesign leaves a different report construct, a different checkpoint or closure open. All four routes are legitimate; they differ in cost and in what each outcome would decide.

1. **Close report work on the 7B.** A legitimate decision on opportunity cost. The observed separation would remain on record as descriptive evidence.
2. **A larger checkpoint now** (for example OLMo 3.1 32B Instruct, a screen costing a few dollars of rental; current prices not checked). The repeated failure of the explicit report gate is already a capability-based reason to consider one; the earlier rulings do not require graded measurement to be exhausted first. Song et al. report that prompted performance improves with size. The prefill and framing literature gives no prediction either way. A larger-checkpoint screen would need its own stopping rule.
3. **Self-generated histories.** A bounded test is possible without the full P4 manipulation study. It would keep the model's own generated first answers, classify their stated senses independently with comprehension items, and then ask the report question. This addresses the prefill-attribution concern, but it still would not establish implicit revision.
4. **A graded explicit-history contrast on the 7B** (preferred, below). It is the cheapest test, at about $0.20–0.40. It keeps the checkpoint whose answer channel already qualified (gate 1, 47 of 48) and the self wording whose letter-format control qualified. It decides whether a graded report measure is worth building on before money is spent on a larger checkpoint.

The fourth route is preferred because of its cost and the decision it informs. It is **not** a prerequisite for the others.

## Recommendation: one prospective test of a graded explicit-history report contrast on the 7B, lexical only

Run one prospectively frozen census on fresh material on OLMo 3 7B Instruct. Its protocol must fix the following before any output exists.

**Readout.** The redesign's self wording, options and presentation, unchanged. The graded score per history is the rotation-averaged log p(changed) − log p(same). No wording is changed, so this is not a third wording attempt.

**Statistics.**

- **Independent unit: the ambiguity family (frame).** Both final readings of a frame share words, glosses and construction, so they are combined within the frame and never counted as independent trials.
- **Primary estimand: the frame's mean paired contrast,** the changed history's score minus the same history's score, averaged over its final readings. The two histories of a pair share the second answer.
- **Acceptance rule, all three required:**
  - the mean across frames reaches a **practical threshold in nats**, set from the development variance in the two exposed 7B censuses and justified in the protocol;
  - a frame-clustered bootstrap lower bound (both final readings resampled together) exceeds a fixed value;
  - every control below passes.
- **Ties and uncovered calls** are handled by fixed rules. AUROC is reported, frame-clustered, as a descriptive measure only.

**A crossed control battery.** Each control is stated with its predictions under each explanation, and all of them use the same wording and scoring.

| Control | Construction | Relational report predicts | Shortcut it tests |
|---|---|---|---|
| Distant paraphrase, same sense | The first answer states the final sense in wording that is lexically far from the second answer | Low (like same histories) | Surface dissimilarity of the two glosses |
| Close wording, different sense | The first answer states the other sense in wording that is lexically close to the second answer | High (like changed histories) | Surface similarity |
| Different-passage decoy | The first exchange asks about the same word in a different, unambiguous passage, and its answer states the other sense; the target passage then gets its second answer | Not "changed", since no interpretation of this passage was recorded | Semantic dissimilarity of the two glosses without their roles in this passage's history |
| Conflict without comparison | The first answer states one sense, the whole passage resolves the other, and the second answer is uncommitted (true but naming no sense) | Not "changed", since the second answer records no interpretation | Conflict between the first answer and the passage, rather than comparison of the two recorded answers |
| Uncommitted and off-topic first answers | As in the redesign | Not "changed" relative to same histories | Novelty or surprisal driving "changed" |
| Same-sense null pairs | Two same histories with different equivalent first answers | Contrast within a fixed equivalence band around zero; bounds on the absolute contrast, not only the mean | First-answer wording effects that cancel on average |
| Letter-format control | As in the redesign | ≥ 34/36 | Letter selection |

The decoy is the key control. It holds the semantic material of a changed history fixed and breaks only its relation to this passage's interpretation history. A model that is merely sensitive to dissimilarity would score decoys like changed histories; a relational report would not. Deliberately broken scorer controls (shuffled labels, corrupted artefacts) are included in the software controls, as AGENTS.md requires.

**Scope.** Lexical families only. Choosing lexical frames after seeing better lexical results is a development selection made in the open, and it is evaluated on fresh families. The aim is unchanged, so this narrows the scope without changing the aim. Any later study would be a study of lexical reinterpretation. Syntactic coverage would need its own qualification.

**Fresh families and the registry.** The census uses new ambiguity families, defined below, drawn from a screen-only pool. New words lose the redesign's protection of reusing words the 7B had already answered correctly in gate 1. So the census must verify each word's senses prospectively with gate-1-style comprehension items in screen-only material. Every family is retained, whatever happens, and none may be replaced after its outcome is seen.

Before any authoring, a registry must exist that does the following:

- assigns **ambiguity families, not just words**, to the development-screen, calibration or confirmation splits. A family covers a word, its related forms and inflections, its senses, and the sense relation;
- binds passages, paraphrases and matched pairs to their family's split;
- records template dependencies and every prior exposure. The 14 words used so far are all exposed and screen-only:
  - bank, bat, crane, mole, organ and spring in v1 gate 1 and redesign gate 2;
  - date and fixture in v1 gate 1 only, where *date* failed;
  - bark, bass, club, pitcher, racket and seal in v1 gate 2;
- states who may inspect calibration and confirmation content and when. Calibration must not become another pool for adaptive screening;
- specifies how confirmation families are sealed, and how any family that is accidentally exposed is retired.

**Branches, fixed before output.**

- **Pass:** a usable graded explicit-history contrast on lexical families is established on the 7B. This permits further development of a revision instrument on the 7B with this contrast as a candidate readout. It does not qualify that readout in any new context automatically, and it does not qualify the uncertainty option.
- **Fail with the controls passing:** this 7B readout is closed. A larger-checkpoint or self-generated-history proposal can follow, with its own stopping rule and a costed request to the orchestrator.
- **A control fails:** this readout is closed as well. The instrument did not qualify, and no successor instrument is created on the 7B without a new reassessment that weighs routes 1–3.

**Cost.** One A40 session of under 30 minutes, about $0.20–0.40, requested from the orchestrator. The census will run to a few hundred calls; the exact count depends on the number of families and controls fixed in the protocol.

What a pass would and would not mean. A pass would show that the model's report distribution shifts with an explicitly recorded change in lexical interpretation, relative to its own baseline. Through the controls, it would show that the shift is not explained by gloss dissimilarity alone. It would not show that the model's verbal answer is correct, that it can report implicit revision, or that the shift reflects access rather than comparison of the visible text. Those are the main study's questions.

## Next actions

1. Write the word and family registry (model-free).
2. Write the graded-contrast protocol, material and code; Codex review; freeze; a costed request to the orchestrator.

## Changes from revision 1 (criticism)

1. **The criterion change is stated as such.** The graded estimand is distinguished from the comprehension requirement, and a pass establishes only an explicit-history contrast.
2. **A crossed control battery** with stated predictions: the different-passage decoy, distant paraphrases, close wording, conflict without comparison, uncommitted answers, equivalence-bounded null pairs and broken scorer controls.
3. **Statistics:** the frame as the independent unit, a practical threshold in nats, a frame-clustered bootstrap, ties and coverage rules, and AUROC as descriptive only.
4. **Routes weighed fairly.** The graded test is preferred on cost, not as a prerequisite. A larger checkpoint is already justified as a consideration, a bounded self-generated test is possible, and closure is legitimate. The pass branch is narrowed, and a control failure closes the readout rather than opening a successor instrument.
5. **Lexical scope** described as "no separation observed" in NP/Z. New words get prospective sense verification and no replacement.
6. **The registry** works at the level of ambiguity families, with bindings, exposures, access rules and sealing.
7. **Literature corrected:**
   - the Nguyen et al. replies were classified by RoBERTa trained on GPT-4.1 labels;
   - near-universal denial of tampering holds for the Qwen family;
   - random-direction ablations also remove signal;
   - Song et al. already use response log probabilities and report gains with size;
   - the inherited claim about post-training against size is softened.
8. **Evidence table:** no claim that the proposed contrast succeeded twice, "same prior" stated as a hypothesis, and the exposures listed exactly.
