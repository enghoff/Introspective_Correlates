# Independent criticism: report-route reassessment after the 7B redesign

1 December 2026. Critic: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions at commit `7015da2`. It read the governing documents and cited records, and both papers online. It did not reconstruct raw logits. No file was changed (`git status` checked afterwards).

## Prompt

```
You are an independent critic. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 7015da2 (clean). Read AGENTS.md (research-conduct rules), docs/study-design.md (the project's question, hypotheses and primary estimand) and docs/plan.md (status line) first.

Under criticism: docs/report-route-reassessment-v1.md, an investigator proposal written after the frozen next action reassess_report_route_on_7b_no_further_wording_redesign. Its evidence is in:
- docs/results/capability-screen-v1-qwen15/README.md (1.5B screen);
- docs/results/capability-screen-v1-olmo7b/README.md (7B screen, gate 2 failed);
- docs/results/report-redesign-v1-olmo7b/README.md (the single 7B wording redesign), with its protocol docs/report-wording-redesign-v1.md and result review docs/reviews/report-redesign-v1-olmo7b-result.md;
- the earlier route reassessment docs/route-reassessment-v2.md and its rulings on larger checkpoints.
Its literature claims cite arXiv 2606.23671 and 2503.07513. Check them if you can reach them; say if you cannot.

The proposal argues that the study design's primary report estimand is graded and baseline-adjusted, so the screens' argmax gate was stricter than needed. It recommends one prospective graded-report qualification on the 7B (lexical frames only, the redesign's self wording unchanged, a paired report-log-odds contrast with known-null and known-positive controls, fresh words from a new screen-only pool), with fixed branches.

Questions:
1. Is the recommendation a legitimate prospective step, or a criterion changed after seeing the data, a disguised third wording attempt, or tuning toward a hoped-for finding? AGENTS.md says a changed criterion must be recorded and evaluated on fresh material, and to step back after two unsuccessful redesigns and consider a genuinely different route. Does the proposal meet those rules? Is the argument from the study design's estimand sound, or does it misread the design's requirement to "calibrate that the model can understand these questions"?
2. Would a pass on the proposed graded criterion carry the meaning the proposal claims? What alternative explanations could produce a positive paired contrast on explicit lexical histories without the report tracking a recorded change? Examples: semantic dissimilarity of the two visible glosses, first-answer wording, lexical priming of "changed", or the second answer's content. Are the proposed known-null and known-positive controls adequate to exclude them, and what is missing?
3. Is restricting to lexical families justified, and is it correctly described as a scope narrowing rather than an aim change?
4. Are the routes considered complete and fairly weighed, especially a larger checkpoint now, self-generated histories, and closing the report route? Is the recommended branch structure sound?
5. Is the word-registry step (development-screen, calibration and confirmation pools) adequate to protect later confirmation material?
6. Are the evidence table and literature section accurate against the cited records?

Report: a verdict line (supports the recommendation / supports it with listed changes / does not support it, with the alternative you would choose); findings ranked by severity with file and line; and anything you could not check, with the reason.
```

## Response (verbatim)

**Verdict: supports the recommendation with listed changes.** One fresh, bounded development test of the graded readout is defensible. As written, however, its controls do not justify declaring report comprehension qualified. I would retain the 7B test, strengthen its controls and statistics, and narrow its pass branch.

Reviewed snapshot: `7015da20a180ba3538ab3a429afed555f519c0b9`. No files were changed.

1. **High — the primary estimand does not replace the report-comprehension requirement.**  
   [Reassessment:47–51](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:47), [pass branch:74](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:74); [study design:23](/D:/introspective-correlates/docs/study-design.md:23).

   The mathematical point is sound: a constant preference for “same” can coexist with useful paired discrimination. Absolute argmax accuracy is therefore not necessary for estimating a graded effect. But “stricter than the estimand” does **not** establish “stricter than necessary for comprehension qualification.” These are different requirements.

   The design separately requires understanding the report question, including uncertainty options. A weak semantic association with the answer word “changed” could satisfy a graded criterion while the model still fails that requirement. Calling the original gate unnecessarily strict is premature.

   This is explicitly a **criterion change motivated by observed results**, not a previously specified qualification analysis. That does not make it illegitimate: AGENTS.md permits recorded changes tested on fresh material. Preserve the old failures and describe the new test as qualification of a different measurement criterion. Its pass should establish a usable **explicit-history contrast**, with comprehension supported only to the extent demonstrated by additional controls.

2. **High — the controls cannot distinguish relational reporting from several plausible shortcuts.**  
   [Reassessment:65–70](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:65), [claimed meaning:79](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:79).

   Holding the second answer identical within a pair excludes an explanation based **solely** on that answer. Cancelling a constant “same” offset is also useful. Neither excludes:

   - Semantic dissimilarity between the two visible glosses, without tracking their temporal roles.
   - Particular first-answer words raising the probability of “changed.”
   - Conflict between the first answer and the completed passage, rather than comparison with the recorded second answer.
   - Novelty, contradiction or surprisal eliciting “changed” through an answer convention.

   The proposed equivalent-gloss null tests some wording effects, but it does not test semantic-distance effects: its glosses are equivalent precisely where the main changed histories are not. Moreover, null contrasts can average to zero while containing large, opposing wording effects.

   The letter-format control establishes option selection, not semantic comparison. The optional explicit statement that the answers differ is a positive control for following an answer cue; it cannot establish use of the history.

   Before freezing, add a small crossed control battery: distant paraphrases expressing the same sense; close wording expressing different senses; both final senses with identical first-answer strings reused across conditions; and missing or uncommitted first readings. Include a control that breaks the relevant temporal/history relation while preserving comparable semantic material. Specify predictions for each alternative, and include deliberately broken scorer controls as AGENTS.md requires. These need not establish introspection—the proposal correctly disclaims that—but they must establish more than generic dissimilarity sensitivity.

3. **High — the proposed statistical gate can pass a negligible or dependent signal.**  
   [Reassessment:65–69](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:65).

   Counting positive paired contrasts tests direction, not useful magnitude. Arbitrarily small positive differences can produce an excellent sign count. The design explicitly calls for a practical effect size and precision planning.

   Also, two final readings of one frame share words, glosses and construction. They are not independent Bernoulli trials. A conventional sign test over all final-reading pairs would overstate independent evidence. A permutation test needs an explicit exchangeability argument; deterministic construction does not supply one automatically.

   Freeze the independent unit, treatment of ties and uncovered calls, family-level inference, practical contrast threshold in nats, null-equivalence bounds and the joint acceptance rule. Preserve both final readings within each resampled family. State whether AUROC is descriptive or an additional gate. A pooled AUROC does not substitute for the paired estimand.

4. **Moderate — this is permissible reassessment, but the route comparison unfairly makes the graded test compulsory.**  
   [Reassessment:55–57](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:55), [branches:73–76](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:73).

   It is not a disguised third wording attempt if the self wording, options and presentation remain unchanged. There was one original screen and one wording redesign on the 7B, not two unsuccessful wording redesigns. The frozen redesign explicitly permits reassessment of a different report construct, checkpoint or closure: [redesign protocol:107](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:107). The present document steps back and considers those routes. Fresh material and a finite stopping rule make one further measurement-development test defensible; they do not grant unlimited subsequent rescues.

   Nevertheless:

   - **Larger checkpoint now:** repeated failure of the explicit report gate already supplies a capability-based reason to consider it. Earlier rulings do not require exhausting graded measurement first. The claim that the graded result is the “missing piece” is unsupported.
   - **Self-generated histories:** these need verification, but they need not await the full P4 manipulation study. A bounded test can retain generated answers, independently classify their stated senses and assess reporting. This tests the attribution concern, although it still would not establish implicit revision.
   - **Closure now:** it preserves the observed separation as descriptive evidence; it does not “discard” it. Closure is a legitimate opportunity-cost decision.

   Keep the proposed test as the preferred economical option, not a logically required prerequisite. A pass should permit further revision-instrument development, not transfer qualification automatically. A scientific fail should close this 7B readout; any larger-checkpoint proposal should have its own stopping rule. “Control failure → reassess” also needs a boundary against indefinitely creating successor instruments.

5. **Moderate — lexical restriction is reasonable, but its justification is selected and its generalization must remain narrow.**  
   [Reassessment:25–26](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:25), [scope:71](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:71).

   Lexical-only development retains the project’s causal question and is therefore a scope narrowing, not an aim change. Choosing it after seeing better lexical results is acceptable development selection when disclosed and evaluated on fresh families.

   However, “NP/Z frames show no graded separation” should consistently say **no separation was observed**. Neither census supplies an equivalence test. The later study must remain a study of lexical reinterpretation; syntactic coverage or broad interpretive generality would require separate qualification.

   New words also remove the redesign’s protection of using words already answered correctly in gate 1. Prospectively verify their senses within screen-only material, retain all failures, and prohibit replacement until a favourable pool appears.

6. **Moderate — a word registry is necessary but insufficient for confirmation protection.**  
   [Reassessment:72](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:72); [AGENTS.md:14](/D:/introspective-correlates/AGENTS.md:14).

   Splitting before authoring is good. But the required unit is an **ambiguity family**, not merely a word. Different words can instantiate the same sense relation, paraphrase pattern or construction; different inflections can belong to one family.

   The registry should bind senses, related forms, passages, paraphrases and matched pairs to a split; identify template dependencies; record prior exposures; and specify who may inspect confirmation content and when. Decisions and thresholds must use screen/development material only. Calibration must not become another adaptive screening pool. Confirmation access needs an explicit freeze and exposure-retirement procedure.

   The proposed registry is an adequate starting action, not yet an adequate protection scheme.

7. **Moderate — the literature is reachable, but its summary contains material qualifications and factual errors.**  
   [Reassessment:35–43](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:35).

   I reached both papers.

   For Nguyen et al., the title, authors, version, licence, model range and reported −5.4 to +41.8 percentage-point range agree. But the full corpus was classified by **RoBERTa trained on GPT-4.1 labels**, not directly judged throughout by GPT-4.1. Near-universal tampering denial describes the Qwen family, not every tested family. The range concerns all 1,085 prompts per model, distinct from the behaviour-change subset. Random-direction ablations also remove substantial signal, weakening a refusal-specific interpretation. Its relevance here is analogy, not evidence identifying the 7B’s failure mechanism. [Primary paper](https://arxiv.org/html/2606.23671v2).

   Song et al.’s broad summary is fair, but its metalinguistic measure already uses **response log probabilities**. It does not directly establish an argmax-versus-graded-report distinction. It also reports size-related improvements in prompted task performance, which belongs in a balanced route comparison. Add the version, licence and these contrary considerations. [Primary paper](https://arxiv.org/html/2503.07513).

   The inherited claim that post-training and elicitation matter “at least as much as size” is stronger than heterogeneous task comparisons establish.

8. **Low — the evidence table largely matches the records, but overstates what repeats and what “prior” means.**  
   [Reassessment:17–29](/D:/introspective-correlates/docs/report-route-reassessment-v1.md:17).

   The reported counts, medians, rounded AUCs and format-control disposition agree with the cited result records and archived reconstruction. The redesign AUC was prespecified **as descriptive**, correctly distinguished from the post-hoc v1 analysis. Retaining the record-format failure and cyclic-successor alternative is appropriate.

   Two corrections matter:

   - Global AUC and separate condition medians do not establish that the **proposed within-frame contrast** succeeded twice. Report that distinction; do not call this replication of the proposed gate.
   - “Dominated by a ‘same’ prior” is a hypothesis about the failure. Near-constant “same” responses are observed; misunderstanding or noncomparison could produce them too. Within-pair subtraction removes a constant offset, not all content-dependent bias.

   The statement about “14 exposed words … apart from date … and fixture” is ambiguous. The redesign explicitly records *date* as exposed and failed, and *fixture* as unused there. The registry should list exact exposure and retirement status rather than rely on that sentence.

I could check the governing documents, cited result records, frozen redesign and archived review, and both requested papers online. I did **not** independently reconstruct the raw logits, rerun neural inference, verify billing, or check current 32B rental costs; numerical agreement here is against the cited records, including their prior independent reconstruction. I did not re-audit the additional papers summarized in the earlier reassessment. No proposed registry or graded protocol yet exists to inspect.

## Investigator answers

The verdict was "supports the recommendation with listed changes". All eight findings are accepted, and revision 2 adopts them. Its closing section lists the changes.

1. **The estimand does not replace comprehension.** Accepted. The proposal now calls the graded test a criterion change motivated by the results. A pass establishes only a usable explicit-history contrast, supports comprehension only as far as the controls show, and does not qualify the uncertainty option.
2. **Controls.** Accepted. A crossed battery is added, each control with its predicted outcome. The central addition is a different-passage decoy: it keeps the semantic material of a changed history and breaks only its tie to this passage's interpretation history. The battery also has distant paraphrases of the same sense, close wording for a different sense, and a conflict-without-comparison control (the second answer uncommitted while the passage resolves the other sense). Uncommitted first answers, null pairs with bounds on the absolute contrast, and broken scorer controls complete it.
3. **Statistics.** Accepted. The frame is the independent unit, and its final readings are resampled together. The threshold is a practical one in nats, set from the development variance. Acceptance needs that threshold, a frame-clustered bootstrap bound and every control to pass. Ties and coverage follow fixed rules, and AUROC is descriptive only.
4. **Routes and branches.** Accepted. The graded test is preferred on cost, not as a prerequisite. A larger checkpoint is already a legitimate consideration, a bounded self-generated test is possible, and closure is legitimate. A pass permits further development only. A failure of either kind closes this 7B readout, and a control failure does not open a successor instrument without a new reassessment.
5. **Lexical scope.** Accepted. NP/Z is now described as "no separation observed", and the later study would concern lexical reinterpretation only. New words need prospective sense verification, every family is retained, and none is replaced.
6. **Registry.** Accepted. It works at the level of ambiguity families, binding passages, paraphrases, pairs and templates to a split. It records exposures, sets access rules, keeps calibration from becoming an adaptive pool, and defines sealing and retirement.
7. **Literature.** Accepted. The Nguyen et al. classifier, the scope of the tampering finding, the full-prompt range and the random-direction ablations are corrected. Song et al. are described as using response log probabilities and as reporting gains with size. The inherited claim about post-training against size is softened.
8. **Evidence table.** Accepted. The table no longer claims the proposed contrast succeeded twice, states "same prior" as a hypothesis, and lists the exposures exactly.

