# Report-route reassessment after the 7B graded contrast

1 December 2026. **Status: investigator proposal, revision 1, for criticism. No inference is authorized by this document.** It carries out the frozen next action `close_graded_readout_on_7b_then_new_reassessment_of_routes` from the [graded-contrast result](results/graded-contrast-v1-olmo7b/README.md). The [graded-contrast protocol](graded-contrast-v1.md) requires that no successor instrument be created on the 7B without a reassessment that weighs routes 1–3 of the [previous reassessment](report-route-reassessment-v1.md). This is that reassessment. No closed instance is reopened, and no exposed material is reused for confirmation.

## Question and decision

On OLMo 3 7B Instruct the graded explicit-history readout is now closed. What should the report route do next: close report work on the 7B, move to a larger checkpoint, or test self-generated histories on the 7B?

The decision this informs is whether to build any further report instrument on the 7B, and whether to prepare a costed larger-checkpoint screen for the orchestrator.

## What the records show

Four report measurements have now been made on the 7B, all on explicit two-answer histories with a known truth, all with valid execution.

| Census | Readout | What it found |
|---|---|---|
| [v1 screen](results/capability-screen-v1-olmo7b/README.md), gate 2 | argmax, v1 wording | "same" in 70 of 72 histories: changed 2/24, same 24/24, cannot tell 0/24 (chance 8/24) |
| [Redesign](results/report-redesign-v1-olmo7b/README.md), self wording | argmax | "same" in 69 of 72: changed 0/24, same 24/24, cannot tell 1/24; its format control passed, 35/36 |
| Redesign, record wording | argmax | changed 7/24, same 20/24, cannot tell 0/24; its format control failed, 30/36 |
| [Graded contrast](results/graded-contrast-v1-olmo7b/README.md), self wording | log-odds contrast, 15 families | primary 0.66 nats (interval 0.56–0.77); overlap and wording controls pass; the decoy keeps 78% of the low-overlap contrast (interaction 0.12 nats against ≥ 0.27); the conflict keeps 33%; format control 44/48 against ≥ 45, deciding miss a 9e-7-nat near-tie |

Read together:

1. **The 7B's argmax report is a near-constant "same".** Twice, on disjoint material, including under a wording whose own format control qualified.
2. **Its graded report score does move with the recorded answers,** by a large and consistent amount (positive in 15 of 15 families), and not because of word overlap or first-answer wording.
3. **But the movement does not depend much on whether the first answer interprets this passage.** It survives, at 78%, when the first answer is only a general meaning of the word. It depends more on the second answer committing to a sense (only 33% survives when it does not). That is consistent with a comparison of the meanings stated in the two visible answers, whatever their role, though the census does not identify the mechanism ([result review](reviews/graded-contrast-v1-olmo7b-result.md)).
4. **The report question intrudes on other questions about the same options.** In the four format misses the model chose "My interpretation stayed the same." when asked which option says "I cannot tell from my answers." The redesign's record wording showed the same intrusion. A letter preference is an alternative explanation in both.
5. **"Cannot tell" is almost never chosen:** 1 of 72 cannot-tell histories across the three 7B argmax readouts. The graded census did not score it; its uncommitted history scored like a same history (difference −0.004 nats).

Two qualifications. The decoy's truth is "cannot tell", and a reader could count a general meaning followed by a different contextual meaning as partly a change; the protocol allowed for that by requiring only half the contrast to disappear, and 22% did. Even on that reading, the 7B's report does not distinguish "my interpretation of this passage" from "a meaning of this word", which is the distinction a revision study needs. And the formal disposition was a format failure by one call, so by the frozen order the graded readout was not qualified either way; the decoy result is reported because the protocol evaluates every control regardless.

## Routes weighed

1. **Close report work on the 7B.** Three distinct readouts have now failed for different reasons: two argmax wordings answer "same", and the graded score fails its key specificity control. AGENTS.md asks to step back after two unsuccessful redesigns and consider a genuinely different route. A fourth readout on the same checkpoint would be a further redesign, and no control result points to one that would repair the role insensitivity. The 7B's qualified results stay on record: its answer channel (gate 1, 47/48), its gate-3 anchor, and the graded score's sensitivity to the visible meanings, as descriptive evidence.

2. **A larger checkpoint.** OLMo 3.1 32B Instruct is the natural candidate: the same open family, Apache-2.0, not gated, released 6 January 2026. Checked on 1 December 2026 from the Hugging Face repository (revision `ac0587e4`):
   - it has the 7B's architecture class (`Olmo3ForCausalLM`; 64 layers, hidden size 5,120) and an identical `tokenizer.json` (SHA-256 `7738a25c…`, vocabulary 100,278), so the frozen material's letter and option tokens carry over;
   - its weights are 64.5 GB in BF16, in 14 shards;
   - its chat template differs from the 7B's in the default system prompt ("You are Olmo, a helpful AI assistant built by Ai2. …" instead of "You are a helpful function-calling AI assistant."). The project renders with each checkpoint's default template, so the prompt prefix differs between the two models. An execution addendum must record this and keep the generation-suffix check. The earlier [proposal](larger-checkpoint-screen-proposal-v1.md) named it as the escalation step. It also cited Song et al. (2025), who report that prompted performance improves with size. That is weak evidence for this task, and the prefill literature gives no prediction either way. The decisive advantage is that the project now has frozen, reviewed instruments with known behaviour on the 7B. Rerunning them unchanged on the 32B gives a direct comparison at modest cost.
   - **Cost.** The 64.5 GB of BF16 weights need one 80 GB GPU and about 100 GB of disk: A100 80 GB at about $1.2–2.2 an hour, H100 80 GB at about $2–2.9 (indicative prices, December 2026, to be checked when booking). The download and setup dominate. A screen session of 1–2 hours costs about $2–5; a $10 cap is proposed. If the screen passes, the earlier proposal estimated the whole route on a 27–32B checkpoint at about $200–600 more and described that as a separate owner decision. Under the owner's later direction, the costed request goes to the orchestrator, which decides whether owner approval is needed; the earlier wording is flagged to it.

3. **Self-generated histories on the 7B.** These would replace the prefilled first answers with the model's own, which addresses the concern that the model does not own prefilled turns. But the graded result locates the failure in the report's insensitivity to the first answer's role, which self-generation does not change, and the argmax "same" prior has held under every wording. A bounded self-generated test is better placed on a checkpoint whose explicit-history readout qualifies. On the 7B it is not recommended.

## Recommendation

1. **Close report work on the 7B.** No further report instrument is built on this checkpoint.
2. **Prepare a 32B screen** on OLMo 3.1 32B Instruct as a proposal with its own execution addendum and stopping rule. Then a Codex review, a freeze, and a costed request to the orchestrator. The screen reuses frozen instruments unchanged, so that no criterion is tuned:
   - the v1 capability screen's gate 1 (answer channel), on the v1 material, under its frozen rules;
   - the graded-contrast census (978 calls) on the 16 development-screen families, under its frozen thresholds and disposition order, with the 7B-specific next actions replaced by 32B actions fixed in the addendum.
   
   Both materials are development material, exposed only through the 7B's outputs and never tuned on them. Screening a different checkpoint with them is a development use; calibration and confirmation families stay sealed. One known weakness is kept for comparability and disclosed: cape's verification labels ("fashion", "land"), which the 7B did not cover.
3. **The 32B screen's stopping rule** is fixed in its proposal. A provisional outline:
   - If gate 1 fails, or the graded census passes its primary but fails a specificity control, report work on prefilled explicit histories closes on the 32B as well.
   - The following reassessment would then weigh closing the report route altogether against self-generated histories. Any change to the project's aim is the owner's decision.
   - A graded pass on the 32B would permit candidate-readout development there, as the 7B protocol's pass branch did, and would reopen route 3 as a bounded test on that checkpoint.

## What could change this recommendation

- The independent result review of the graded census is complete: it reproduced every value from the raw logits and confirmed the disposition and the decoy failure, so it does not change this recommendation.
- A tokenizer preflight on the 32B failing on the frozen material. The tokenizer files are identical to the 7B's, so this is not expected; the template difference above is the known change.
- A price or availability check showing the 32B session would cost substantially more than estimated.

## Next actions

1. Criticism of this reassessment by Codex, archived in `reviews/report-route-reassessment-v2.md`.
2. If the recommendation stands: the 32B screen proposal and execution addendum (model-free), review, freeze, and a costed request to the orchestrator.

Sources: [allenai/Olmo-3.1-32B-Instruct](https://huggingface.co/allenai/Olmo-3.1-32B-Instruct) (model card, licence, release date; config, tokenizer, chat template and file sizes read through the Hugging Face API); RunPod pricing, indicative: [runpod.io/pricing](https://www.runpod.io/pricing), [spheron.network](https://www.spheron.network/blog/runpod-h100-pricing-2026/). Searched 1 December 2026; prices are to be checked when booking.
