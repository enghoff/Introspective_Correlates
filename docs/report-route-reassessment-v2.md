# Report-route reassessment after the 7B graded contrast

1 December 2026. **Status: investigator proposal, revision 2, after [independent criticism](reviews/report-route-reassessment-v2.md). No inference is authorized by this document.** Revision 1 is at `c66ea4f`; the critic supported it with changes, all of which are adopted here and listed at the end. This document carries out the frozen next action `close_graded_readout_on_7b_then_new_reassessment_of_routes` from the [graded-contrast result](results/graded-contrast-v1-olmo7b/README.md). The [graded-contrast protocol](graded-contrast-v1.md) requires that no successor instrument be created on the 7B without a reassessment that weighs routes 1–3 of the [previous reassessment](report-route-reassessment-v1.md). This is that reassessment. No closed instance is reopened, and no exposed material is reused for confirmation.

## Question and decision

On OLMo 3 7B Instruct the graded explicit-history readout is now closed. What should the report route do next: close report work on the 7B, move to a larger checkpoint, or test self-generated histories or another elicitation on the 7B?

The decision this informs is whether to build any further report instrument on the 7B, and whether to prepare a costed larger-checkpoint screen for the orchestrator.

## What the records show

Four report readouts have now been taken on the 7B, all on explicit two-answer histories with a known truth, all with valid execution. They are not four independent replications: the two redesign wordings share histories, and the graded census reuses the redesign's self wording with a different score. They do share the same design assumptions (investigator-authored prefilled answers, a fixed lettered report question), which repeated failure cannot test.

| Census | Readout | What it found |
|---|---|---|
| [v1 screen](results/capability-screen-v1-olmo7b/README.md), gate 2 | argmax, v1 wording | "same" in 70 of 72 histories: changed 2/24, same 24/24, cannot tell 0/24 (chance 8/24 per condition) |
| [Redesign](results/report-redesign-v1-olmo7b/README.md), self wording | argmax | "same" in 69 of 72: changed 0/24, same 24/24, cannot tell 1/24; its format control passed, 35/36 |
| Redesign, record wording | argmax | changed 7/24, same 20/24, cannot tell 0/24; its format control failed, 30/36 |
| [Graded contrast](results/graded-contrast-v1-olmo7b/README.md), self wording | log-odds contrast, 15 families | primary 0.66 nats (interval 0.56–0.77); passes the overlap and wording controls within their bounds (signed wording effect 0.15 nats, absolute 0.19); the decoy keeps 78% of the low-overlap contrast (interaction 0.12 nats against ≥ 0.27); the conflict keeps 33%; format control 44/48 against ≥ 45, the deciding miss a 9e-7-nat near-tie |

Read together:

1. **The 7B's argmax report is a near-constant "same"**, twice on disjoint material, including under a wording whose own format control qualified. This is substantial evidence against continuing the same forced-choice approach on this checkpoint.
2. **Its graded report score moves with the recorded answers,** by a large and consistent amount (positive in 15 of 15 families), and the movement survives the prescribed overlap and wording controls within their bounds.
3. **It fails the decoy criterion.** Most of the contrast survives when the first answer is only a general meaning of the word, and less survives when the second answer stops committing. This is consistent with a comparison of the meanings stated in the two visible answers, whatever their role, but the census does not identify the mechanism ([result review](reviews/graded-contrast-v1-olmo7b-result.md)). One alternative deserves explicit weight: in the decoy, the report question still says the first answer "was about the start of the passage" and asks the model to judge "only from what those two answers say". A model that follows that instruction literally could keep comparing the two stated meanings even if it can track conversational roles. The crossing removes additive effects of this mismatch, not effects on interpretation or signal strength.
4. **The format misses are consistent with the report question intruding** on another question about the same options. In all four, the model chose "My interpretation stayed the same." when asked which option says "I cannot tell from my answers.", and the redesign's record wording showed a similar pattern. All four were A-target, C-response misses, so a letter preference is not excluded.
5. **"Cannot tell" is almost never chosen:** 1 of 72 cannot-tell histories across the three argmax readouts. In the graded census the uncommitted history scored like a same history (difference −0.004 nats).

Two qualifications. A reader could count a general meaning followed by a different contextual meaning as partly a change; the protocol allowed for that by requiring only half the contrast to disappear, and 22% did. And the formal disposition was a format failure by one call, so the graded readout was not qualified either way under the frozen order; the decoy result is reported because the protocol evaluates every control regardless. Neither result establishes an absence of introspection or of report ability in general.

## Routes weighed

1. **Close report work on the 7B.** This is a discretionary decision on opportunity cost, not a finding that the 7B cannot report. Three forced-choice readouts with a lettered report question have failed: two argmax wordings answer "same", and the graded score fails its key specificity criterion. AGENTS.md asks to step back after two unsuccessful redesigns. No control result points to a forced-choice repair. The 7B's qualified results stay on record: its answer channel (gate 1, 47/48), its gate-3 anchor, and the graded score's sensitivity to the stated meanings, as descriptive evidence. Three genuinely different 7B tests remain possible and are deprioritized, not refuted:
   - **Self-generated histories** would test naturally produced, coherent histories instead of investigator-authored turns. Generation provenance is not itself an observable variable, since identical tokens are processed identically whoever wrote them. A useful test would need to keep genuine generation, classify stated senses independently, retain every attempt, set a minimum changed and same yield, and compare with text-identical replay, with selection, confidence and cache-execution differences considered.
   - **Free-text reports scored independently** would test whether letter selection and the constrained response suppress usable reporting. They would need a rubric frozen before outputs, blinded scorers, retained ambiguity and non-response, and positive, null and broken controls. They would remain explicit-history reporting.
   - **Another construct** (abruptness, uncertainty, surprise) could be a secondary measurement. It could not substitute for independently measured interpretive revision without a stated bridge, and making it the aim would be the owner's decision.

   None of these is required before a larger-checkpoint screen. If the 32B screen fails, they return to the next reassessment, on whichever checkpoint is then preferred.

2. **A larger checkpoint: OLMo 3.1 32B Instruct.** It is in the same open family, Apache-2.0, not gated, released 6 January 2026. Checked on 1 December 2026 from the Hugging Face repository (revision `ac0587e4`):
   - it has the 7B's architecture class (`Olmo3ForCausalLM`; 64 layers, hidden size 5,120) and an identical `tokenizer.json` (SHA-256 `7738a25c…`, vocabulary 100,278), so the frozen material's letter and option tokens carry over;
   - its weights are 64.5 GB (about 60.1 GiB) in BF16, in 14 shards;
   - its chat template differs from the 7B's in the default system prompt ("You are Olmo, a helpful AI assistant built by Ai2. …" instead of "You are a helpful function-calling AI assistant."), and both templates contain tool-handling logic. The project renders with each checkpoint's default template, so the prompt prefix differs between the two models.

   **What the literature does and does not predict.** Song et al. (2025) report that prompted linguistic-task performance improves with size, but find no privileged self-access, and their measure already uses response probabilities. Macar et al. (ICML 2026) examine OLMo-3.1-32B itself across training stages: the base model does not discriminate injected from control trials, and after DPO it reaches TPR−FPR of +9.8 points. That implicates post-training and elicitation format, and shows that a constrained response format can matter ([route reassessment v2](route-reassessment-v2.md)). Hahami et al. report broadly improving localization with scale, with smaller models also succeeding. Lindsey finds the most capable Claude models generally best, with strong post-training and context dependence. None of this predicts that size will repair this readout. The 32B is a reasonable candidate with open provenance, not a demonstrated remedy, and the comparison is of checkpoints and configurations, not of parameter count alone: training, post-training and the system prompt all differ.

3. **Self-generated histories on the 7B now.** Deprioritized, for the reasons in route 1. A bounded self-generated test is better placed after the 32B screen. It would go on whichever checkpoint the screen leaves preferred, with the safeguards listed above.

## Recommendation

1. **Close further forced-choice report work on the 7B,** as an opportunity-cost decision. No further report instrument is built on this checkpoint unless a later reassessment selects one of the untested elicitations above.
2. **Prepare a bounded 32B development screen** on OLMo 3.1 32B Instruct: a proposal with its own execution addendum, exhaustive decision table and stopping rule, then a Codex review, a freeze and a costed request to the orchestrator. Its purpose is to decide whether the 32B qualifies the **graded explicit-history contrast** as a candidate report readout. It reuses frozen instruments unchanged, so that no criterion is tuned:
   - **v1 gate 1** (answer channel) on the v1 material, under its frozen rules;
   - **the graded-contrast census** (978 calls) on the 16 development-screen families, under its frozen thresholds and disposition order. This is the primary gate;
   - **the redesign's self-wording block,** unchanged, with its own format control and frozen categorical criteria, as a prespecified secondary readout. It tests whether categorical reporting and the uncertainty option work, which the graded census cannot qualify. Its outcome is reported, but it does not override the primary decision;
   - **argmax choices** from the graded census's retained distributions, reported descriptively.

   Gate 3 is not included: it measures perturbation localization, not revision reporting.

   **Material and comparability.** All three materials are development material. The v1 material has been exposed through the Qwen 1.5B and 7B screens, and the redesign and graded material through the 7B. None was tuned on those outputs. Screening a different checkpoint with them is a development use, and the calibration and confirmation families stay sealed. The instruments and the checkpoint choice are development-selected, so the screen is neither fresh confirmation nor an unbiased scaling experiment. Cape is kept with its indirect verification labels and the same exclusion rule. The result reports both the checkpoint's own usable-family estimates and a comparison on the families usable for both checkpoints, because different exclusions could otherwise change the apparent difference. A common-system-prompt arm is not included; without it, prompt effects and checkpoint effects are not separated, and the record will say so.

3. **The 32B addendum's decision table** must be exhaustive and ordered before any output. At minimum:

   | Outcome | Interpretation and action |
   |---|---|
   | Engineering or resource stop before scientific output | No scientific result; only the bounded resource retry |
   | Computational invalidity | Reproduce the fault; at most one reviewed repair rerun |
   | Gate 1 fails | Answer channel unqualified, with coverage or format failure distinguished from semantic errors; the graded result is reported but not interpreted as qualification |
   | Graded format below 45/48, or fewer than 12 verified or usable families | Instrument failure; close that instance without a negative claim about reporting |
   | Valid instrument, primary below 0.35 nats or its lower bound below 0.15 | Close the graded readout on the 32B |
   | Primary passes, any specificity control fails | Close as nonspecific; report every control |
   | Gate 1 and every graded gate pass | Candidate-readout development on the 32B only, with no automatic qualification for implicit revision or confirmation |
   | The secondary self-wording readout disagrees with the primary | The primary decides; the disagreement is reported, and no channel is chosen afterwards |

   It must also fix the maximum numbers of censuses (one), resource retries (one), repair reruns (one, after review), the session's elapsed-time fuse and its spend cap. A failure does not automatically authorize another model, wording, prompt or family set. A pass leads to staged development that has to meet the still-unmet requirement of verified histories: another explicit-history pass alone cannot answer the project's causal question.

## Cost and authority

The 64.5 GB of BF16 weights fit one 80 GB GPU for short-context, batch-one inference; that is plausible, not measured, and the addendum's CUDA preflight measures it. About 100 GB of disk is enough only without redundant weight copies. RunPod's pricing page (checked 1 December 2026) lists Secure Cloud A100 80 GB at about $2.09–2.19 an hour, H100 PCIe at $2.89 and H100 SXM at $4.39, with Community Cloud lower. The screen adds the self-wording block (about 250 calls) and gate 1 (96 calls: 48 items in two option orders) to the 978-call census, so scoring stays a few minutes, and the 60 GiB download and setup dominate. One to two hours on an A100 80 GB is about $2–5. The proposed cap is **$10** for one named GPU type, including storage, with a termination fuse.

The earlier proposal's figure of about $200–600 for the whole route on a 27–32B checkpoint is an order-of-magnitude envelope, not a forecast or an allowance. It would be recalculated from the screen's measured throughput and the later stages' actual needs. That proposal called it "a separate owner decision"; the owner's later direction (decisions, 1 December) supersedes that wording for budget. Costed requests go to the orchestrator, which decides whether owner approval is needed. Neither this document nor the investigator acquires any allowance beyond each request. Changing the project's aim, releasing held-out material, submission and external communication still go to the owner.

## Next actions

1. Write the 32B screen proposal and execution addendum (model-free), with the decision table above, a tokenizer and template preflight on the 32B's files, and the cost cap. Then a Codex review, a freeze, and a costed request to the orchestrator.

## Changes from revision 1 (criticism)

1. **The 7B closure** is presented as a discretionary opportunity-cost decision on forced-choice instruments. The decoy failure is described as a failure of this criterion, with the report instruction's literal reading as an explicit alternative. Self-generated histories, free-text reports and another construct are assessed and deprioritized, not refuted.
2. **An exhaustive outcome table** for the 32B addendum, with fixed limits on censuses, retries, repairs, time and spend.
3. **Comparability.** The screen is a checkpoint and configuration comparison, not a scaling test. It reports common-family comparisons, keeps cape under the same rule, and the exposure statement is corrected (v1 material was also exposed through the Qwen screen).
4. **Scope.** The graded census qualifies only the graded contrast. The redesign's self-wording block is added as a secondary readout for categorical reporting and the uncertainty option, and argmax choices are reported descriptively. Gate 3 is excluded.
5. **Language.** The format misses are "consistent with" intrusion; the four readouts are not independent replications; the wording-control claims are bounded.
6. **Literature.** Macar et al. on OLMo-3.1-32B and Lindsey are added. The 32B is a candidate, not a remedy.
7. **Cost and authority.** Pricing is given by SKU, the $10 cap names a GPU type, and the envelope is an order of magnitude. The earlier "separate owner decision" wording is marked as superseded by the owner's later direction.

Sources: [allenai/Olmo-3.1-32B-Instruct](https://huggingface.co/allenai/Olmo-3.1-32B-Instruct) (model card, licence, release date; config, tokenizer, chat template and file sizes read through the Hugging Face API on 1 December 2026); [RunPod pricing](https://www.runpod.io/pricing); literature as recorded in [route reassessment v2](route-reassessment-v2.md), [report-route reassessment v1](report-route-reassessment-v1.md) and the [criticism](reviews/report-route-reassessment-v2.md), whose reader searched on 1 December 2026 and read partial full text of Song et al., Macar et al., Hahami et al., Nguyen et al. and Lindsey, reproducing none.
