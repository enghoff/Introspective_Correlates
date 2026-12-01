# Independent criticism: report-route reassessment after the 7B graded contrast

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions. It criticised revision 1 at commit `c66ea4f` (clean), searched the literature on 1 December 2026 and read partial full text of five papers, reproducing none. No file was changed by the reviewer (`git status` checked afterwards).

## Prompt

```
You are an independent critic. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit c66ea4f (clean). Read AGENTS.md first for the project's research-conduct rules, then README.md, docs/study-design.md and docs/plan.md.

Context. On OLMo 3 7B Instruct, four report readouts on explicit two-answer histories have now run validly:
- the v1 capability screen's gate 2 (docs/results/capability-screen-v1-olmo7b/README.md);
- the single report-wording redesign, with a self wording and a record wording (docs/results/report-redesign-v1-olmo7b/README.md);
- the graded explicit-history contrast (docs/graded-contrast-v1.md; result docs/results/graded-contrast-v1-olmo7b/README.md; result review docs/reviews/graded-contrast-v1-olmo7b-result.md).

The graded contrast's frozen next action is close_graded_readout_on_7b_then_new_reassessment_of_routes. That reassessment must weigh routes 1–3 of docs/report-route-reassessment-v1.md before any successor instrument is created on the 7B. The earlier larger-checkpoint proposal is docs/larger-checkpoint-screen-proposal-v1.md; the owner's later direction on budget requests is the last owner decision in docs/decisions.md.

Under criticism: docs/report-route-reassessment-v2.md (revision 1, investigator proposal). It recommends:
1. closing report work on the 7B;
2. preparing a screen on OLMo 3.1 32B Instruct that reuses frozen instruments unchanged (v1 gate 1, and the 978-call graded census on the 16 development-screen families), with its own execution addendum and stopping rule;
3. not testing self-generated histories on the 7B.

Questions:
1. Does the reassessment read the four 7B results correctly and proportionately, including the decoy failure, the format failure by one near-tie, and the limits the result review imposed on mechanism language? Is closing report work on the 7B justified, or is a cheaper, genuinely different 7B test being dismissed too quickly? In particular, consider self-generated histories, a different elicitation (for example free text scored independently) or a different construct.
2. Is the 32B route well-founded?
   - Is rerunning the same frozen instruments unchanged a sound screen, or does reuse of development material that is exposed through the 7B's outputs, the different default system prompt in the 32B chat template, or the known cape weakness compromise it?
   - Should the screen include other components, such as the redesign's argmax self wording, the gate-3 anchor, or a fresh family set?
   - What should its stopping rule and decision table contain?
3. Authority and cost. Are the cost figures plausible (64.5 GB BF16 weights, 80 GB GPU), and is the handling of the earlier "separate owner decision" wording for the $200–600 whole route consistent with the owner's later direction and with AGENTS.md's owner-authority boundaries? Should anything go to the owner rather than the orchestrator?
4. Anything missing:
   - alternative explanations not weighed;
   - literature that bears on whether report readouts improve with scale (search if you can, and state the date and the depth of what you read);
   - a route the project should take instead.

Report: a verdict line (supports / supports with changes / does not support); findings ranked by severity, each with file and line and a concrete consequence; and anything you could not check, with the reason.
```

## Criticism (verbatim, links made repository-relative)

**Verdict: supports with changes.** Closing the tested 7B report instruments and preparing a bounded 32B development screen are justified. Permanently excluding every different 7B elicitation is not justified by the evidence presented.

The decisive scientific limitation is the decoy failure: over 15 usable families, the low-overlap contrast was 0.538 nats, and 78% survived the role substitution. The interaction was 0.117 nats (95% family-bootstrap interval 0.064–0.168; null reference zero), below the required 0.269 nats. The formal disposition remains the format failure, 44/48 against 45 required. Neither result establishes an absence of introspection.

I reviewed clean commit `c66ea4f`, applying the repository’s instrument, review and survey guidance. I made no files or changes.

1. **High — the rationale for excluding self-generated histories exceeds what the controls identify.**  
   [Reassessment:42](../../docs/report-route-reassessment-v2.md#L42), also [reassessment:25](../../docs/report-route-reassessment-v2.md#L25).

   “The graded result locates the failure” is stronger than the result review permits. It establishes insufficient attenuation under one substitution. It does not establish a stable mechanism that self-generation could not change.

   There is an additional alternative explanation that deserves explicit weight. The decoy changes the first question to a general-definition question, but the report still asserts that the first answer concerned the passage’s start and asks the model to judge **only the two answers**. This conflict is acknowledged in [protocol:71](../../docs/graded-contrast-v1.md#L71). Following that report instruction could preserve semantic comparison even in a model capable of respecting conversational roles. Crossing removes additive effects; it does not remove effects on interpretation or signal strength.

   **Consequence:** retain the frozen decoy failure, but describe it as failure of this qualification criterion—not identification of a general role-insensitivity mechanism. Replace “not because of … first-answer wording” with “survives the prescribed controls within their bounds.” The measured signed wording effect was 0.149 nats and absolute effect 0.193 nats over the same 15 families; neither was zero.

   Closing further work with these forced-choice instruments is a defensible opportunity-cost decision. Closing *all* report work on the checkpoint should be presented as that discretionary decision.

   The genuinely different alternatives deserve these assessments:

   - **Self-generated histories:** plausible as a test of naturally produced, coherent histories rather than investigator-authored turns. However, generation provenance alone is not an independently observable “ownership” variable: identical tokens processed identically by the same decoder do not carry a tag saying who generated them. A useful proposal would preserve genuine generation, independently classify stated senses, retain all attempts, specify minimum changed/same yield, and compare with text-identical replay. Selection, confidence and cache-execution differences would need consideration.
   - **Free text scored independently:** directly tests whether letter selection and constrained response conventions suppress usable reporting. Freeze the scoring rubric before outputs; blind scorers to assignments; retain ambiguity and nonresponse; calibrate with positive, null and broken controls. It would remain explicit-history reporting, not evidence about implicit revision.
   - **Another construct:** abruptness, uncertainty or surprise could be useful secondary measurements, but cannot substitute for independently measured interpretive revision without a stated bridge. Making one the project’s new aim would require the owner.

   I would **not require another 7B experiment before the 32B screen**. I would require an honest explanation that these alternatives remain possible but are being deprioritized.

2. **High before execution — the proposed stopping outline omits important outcomes.**  
   [Reassessment:52](../../docs/report-route-reassessment-v2.md#L52), compared with [frozen disposition:120](../../docs/graded-contrast-v1.md#L120).

   The outline covers gate-1 failure, primary-pass/specificity-failure and a graded pass. It does not explicitly cover computational invalidity, format/coverage failure, primary failure, or disagreements between answer channels.

   **Consequence:** the 32B addendum needs an exhaustive, ordered decision table before any output. At minimum:

   | Outcome | Required interpretation and action |
   |---|---|
   | Engineering/resource stop before scientific output | No scientific result; only the explicitly bounded resource retry |
   | Computational invalidity | Reproduce the fault; any reviewed repair rerun must have a fixed allowance |
   | Gate 1 fails with inadequate coverage/format | Answer channel unqualified; distinguish this from demonstrated semantic errors |
   | Graded format below 45/48, or fewer than 12 verified/usable families | Instrument failure; close that instance without a negative introspection claim |
   | Valid instrument, primary below its frozen magnitude/bound | Close this graded readout |
   | Primary passes, any specificity control fails | Close as nonspecific; report every control |
   | All required gates pass | Candidate-readout development only; no automatic qualification for implicit revision or confirmation |
   | Supplemental readouts disagree | Follow a prespecified primary decision; no choosing the successful channel afterward |

   Also fix the maximum number of censuses, retries, repair attempts, elapsed time and total spend. A failure should not automatically authorize another model, wording, prompt or family set.

3. **Moderate — unchanged reuse is sound development screening, but the comparison is not a test of scale alone.**  
   [Reassessment:39](../../docs/report-route-reassessment-v2.md#L39), [reassessment:51](../../docs/report-route-reassessment-v2.md#L51).

   Reusing these exposed development instruments is appropriate for a checkpoint screen. Researcher exposure through 7B outputs is not evidence that the 32B checkpoint has learned those outputs. It does mean the instruments and checkpoint choice are development-selected, so this is neither fresh confirmation nor an unbiased scaling experiment.

   The native system prompts demonstrably differ. Both templates also contain tool-handling logic whose rendered result should be checked with the actual invocation arguments. Using native defaults is reasonable for selecting a usable model-plus-prompt configuration, but improvements cannot be attributed specifically to parameter count. Training and post-training differences remain confounded too. See the official [7B template](https://huggingface.co/allenai/Olmo-3-7B-Instruct/blob/main/chat_template.jinja) and [32B template](https://huggingface.co/allenai/Olmo-3.1-32B-Instruct/blob/main/chat_template.jinja).

   **Consequence:** call this a checkpoint/configuration comparison. Preserve complete rendered inputs, pin the full model revision and tokenizer/template identities, and verify the generation suffix. A common-system-prompt arm is optional; it becomes necessary only if the project wants to distinguish prompt effects from checkpoint effects.

   Cape does **not** invalidate unchanged reuse. Its previous failure was coverage on indirect category labels, despite correct-direction margins. Keep it and apply the same exclusion rule. Report checkpoint-specific usable-family results **and a common-family comparison**, because different verification exclusions can otherwise change the apparent checkpoint difference.

   A fresh family set is unnecessary for this initial screen. Fresh, separately assigned development validation would be valuable before substantial route investment. It must not silently consume calibration or confirmation material. Also correct “exposed only through the 7B”: v1 screen material was exposed through the Qwen screen as well.

4. **Moderate — specify which reporting capability the 32B screen is intended to qualify.**  
   [Reassessment:47](../../docs/report-route-reassessment-v2.md#L47).

   Gate 1 plus the graded census can answer whether the 32B qualifies the **graded explicit-history contrast**. It cannot establish that the uncertainty option or verbal argmax report works; the graded protocol expressly disclaims those qualifications.

   **Consequence:** report argmax choices from the graded census’s retained distributions descriptively, at no additional inference cost. If reliable categorical reporting and uncertainty are actual selection requirements, include the redesign’s unchanged **self-wording block**, with its own format control and frozen criteria. That tests the previously successful letter channel alongside the previously failed categorical report. It need not become an additional gate for a study explicitly choosing a graded estimand.

   I would not require gate 3 for this unhooked reporting screen. It measures perturbation localization, not revision reporting. Include it only if its result informs a concrete intervention-development decision; a miss must not independently trigger another checkpoint escalation.

5. **Moderate — the evidence summary is mostly correct, but repeats language the result review narrowed.**  
   [Reassessment:24](../../docs/report-route-reassessment-v2.md#L24), [reassessment:27](../../docs/report-route-reassessment-v2.md#L27), [reassessment:30](../../docs/report-route-reassessment-v2.md#L30).

   The reported categorical counts agree with the cited records: v1 changed 2/24, redesign-self 0/24 and redesign-record 7/24, against random-choice chance 8/24 per condition. The near-constant self-wording “same” pattern is substantial evidence against continuing the same approach.

   The format treatment is also correct: the deciding miss remains a miss. Equal bare-letter logits do not make the summed option probabilities equal. Relaxing the tie rule would be post hoc, and the independent decoy failure would still prevent qualification.

   Two corrections remain:

   - “The report question intrudes” should be “the misses are consistent with intrusion.” All four graded misses share an A-target/C-response pattern; letter preference remains unresolved.
   - Four readouts are not four independent replications. The redesign wordings share histories, and the graded census reuses the redesign’s self wording with a different score. Repeated failure across distinct material matters, but all measurements retain substantial shared design assumptions.

   **Consequence:** preserve the observed failures while avoiding an inflated count of independent evidence or an identified interference mechanism.

6. **Moderate — the literature supports a bounded screen, not an expectation that size will repair this readout.**  
   [Reassessment:39](../../docs/report-route-reassessment-v2.md#L39).

   I searched on **1 December 2026**. Reading depth was **partial full text**, including relevant original methods/results and selected appendices—not abstract-only—for the following papers. I reproduced none of their experiments.

   - **Song, Hu and Mahowald:** prompted linguistic-task performance improves with size, but their 21-model comparison does not find privileged self-access. Their prompted measure already uses response probabilities. This supports screening comprehension, not a prediction about revision-report specificity. [Paper, §§2–4 and appendices C–G](https://arxiv.org/html/2503.07513).
   - **Macar et al.:** particularly relevant because they examine **OLMo-3.1-32B across training stages**. Their injection-reporting results implicate post-training and elicitation, and distinguish detection from identification. Their structured-response manipulation also shows why a constrained reporting format can matter. This deserves direct discussion in the reassessment. [Paper, §§2–3 and appendices C–D](https://arxiv.org/html/2603.21396).
   - **Hahami et al., IFT:** report generally improving performance with scale on localization and strength comparison, while smaller models also succeed. Results involve layer/strength sweeps, and the text/table discrepancies already recorded by this project warrant caution. These tasks do not establish transfer to natural revision reports. [Paper, §§2–4](https://arxiv.org/html/2607.14111).
   - **Nguyen, Ahmed and Kim:** genuine versus adversarially prefilled outputs yield framing-dependent reports; free-text classification does not eliminate attribution and refusal-related explanations. This motivates the alternatives above but does not show that self-generated histories would repair the 7B. [Paper, §§3–4 and supporting appendices](https://arxiv.org/html/2606.23671v2).
   - **Lindsey:** the more capable tested Claude models generally perform best, with substantial post-training and context dependence. This is capability evidence, not an isolated parameter-count effect. [Methods and systematic comparisons](https://transformer-circuits.pub/2025/introspection/index.html).

   These versions display CC BY 4.0 paper licences. I did not audit separate code or dataset licences or runnable reproduction status.

   **Consequence:** retain the 32B as a reasonable candidate with useful open provenance. Do not characterize it as a demonstrated remedy or invoke a general scale threshold.

7. **Low — the hardware estimate is plausible; pricing and authority need precise boundaries.**  
   [Reassessment:40](../../docs/report-route-reassessment-v2.md#L40), [earlier envelope:58](../../docs/larger-checkpoint-screen-proposal-v1.md#L58), [latest owner direction:217](../../docs/decisions.md#L217).

   The official repository lists approximately **64.5 decimal GB**, about **60.1 GiB**, across 14 weight shards. One 80 GB GPU is a plausible choice for short-context, batch-one BF16 inference. It is not a measured guarantee for the proposed loader, nor for later activation-heavy work. A 100 GB disk allocation is plausible only with controlled caching and no redundant weight copy. [Official files](https://huggingface.co/allenai/Olmo-3.1-32B-Instruct/tree/main).

   The official pricing page currently lists A100 80 GB at **$2.09–2.19/hour**, H100 PCIe at **$2.89/hour**, and H100 SXM at **$4.39/hour**. Thus “H100 $2–2.9” needs a SKU qualification; two hours can exceed the stated $5 expectation. A $10 screen cap remains plausible with a specified SKU, storage charges and an actual termination fuse. Throughput must be measured by the engineering preflight. [RunPod pricing](https://www.runpod.io/pricing).

   The **$200–600 whole-route estimate remains an order-of-magnitude envelope**, not a measured forecast or authorization. Recalculate later stages from screen throughput and their actual intervention/storage requirements.

   On authority, the proposal’s routing is consistent with the owner’s latest direction: **send costed requests to the orchestrator, which determines whether owner approval is needed**. The historical “separate owner decision” wording should remain historical, with its supersession explained. Neither the investigator nor this proposal acquires a $600 allowance. Nothing here requires bypassing the orchestrator to ask the owner directly. An aim change, held-out release, submission or external communication still goes to the owner.

My preferred next route is the revised, bounded 32B screen, preserving the unchanged instruments as a development comparison. Keep further 7B forced-choice work closed on opportunity cost, acknowledge the untested elicitation alternatives, and make the 32B outcome table exhaustive. A pass should lead to staged development that tackles the still-unmet verified-history requirement; another explicit-history pass alone cannot answer the project’s causal question.

I could not check the future 32B execution addendum because it does not yet exist. I did not rerun inference, reconstruct the raw tensors, verify billing or independently hash tokenizer/weight downloads; this review checks the proposal against retained protocols, summaries and the existing independent raw-result review. The browsing tool could not retrieve the abbreviated-revision raw-file URLs, so model checks used the official file pages and resolved commit identity. No sealed family content was inspected.

## Answers

The verdict is "supports with changes". All seven findings are adopted in [revision 2](../report-route-reassessment-v2.md), whose closing section lists the changes.

1. **Self-generated histories and other elicitations.** Adopted. The 7B closure is now a discretionary opportunity-cost decision about forced-choice instruments, not an identified mechanism. The decoy's report-instruction conflict is weighed as an explicit alternative. Self-generated histories (with the reviewer's safeguards), free-text reports and another construct are assessed and deprioritized, not refuted, and none is required before the 32B screen.
2. **Exhaustive outcome table.** Adopted. The table is reproduced as the minimum for the 32B addendum, with fixed limits: one census, one resource retry and one reviewed repair rerun, plus a fuse and a spend cap. A failure does not authorize another model, wording, prompt or family set.
3. **Comparability.** Adopted. The screen is described as a checkpoint and configuration comparison. Templates and revisions are to be pinned and the tool-handling rendering checked. It will report common-family comparisons and keep cape under the same rule. The exposure statement now includes the Qwen screen.
4. **Scope.** Adopted. The redesign's unchanged self-wording block becomes a prespecified secondary readout for categorical reporting and the uncertainty option, and argmax choices from the graded census are reported descriptively. Gate 3 is excluded.
5. **Language.** Adopted: "consistent with" intrusion, no claim of independent replication, and bounded wording-control claims.
6. **Literature.** Adopted. Macar et al. on OLMo-3.1-32B and Lindsey are discussed from the project's existing records. The 32B is a candidate, not a remedy.
7. **Cost and authority.** Adopted. Pricing is given by SKU, and the  cap names a GPU type and includes storage. The –600 figure is an order-of-magnitude envelope. The earlier "separate owner decision" wording is marked as superseded for budget by the owner's later direction, with the owner-authority boundaries unchanged.
