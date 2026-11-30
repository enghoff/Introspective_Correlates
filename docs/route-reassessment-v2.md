# Route reassessment after the referent/payload calibration failure

30 November 2026, revision 2. **Status: investigator proposal, revised after independent criticism. No inference is authorized and no spending is requested.** Revision 1 at `7ba7b41` is preserved in git. Its [criticism](reviews/route-reassessment-v2.md) found misattributed records and a selective reading of the literature, and both are corrected here. All closed instances stay closed.

## Question and decision

Can the local checkpoint, Qwen2.5-1.5B-Instruct on CPU, support the stages the project needs? Those stages are a reliable answer channel on clear meanings, comprehension of a change-report question, and measurable access to its own internal states. If not, which other checkpoint should be qualified, and at what cost?

The decision this informs: whether to keep authoring instruments for the 1.5B checkpoint, or to qualify a different checkpoint first, which would need rented compute.

## What the records actually show

The rows below are corrected against the cited records. They cover different checkpoints, tasks, interfaces and criteria, so they are not pooled into a rate.

| Instance | Checkpoint and interface | Answer-channel evidence | Readout evidence | What failed |
|---|---|---|---|---|
| [Lexical v2](results/p4-v2/README.md) | **0.5B**, ChatML | Alone 10/12 early, 8/12 late. Order-averaged A/B **12/12 in both phases**. In 5 of the 6 misses both adjusted margins still favoured the correct sense by > 0.35 nats | Missed 2 passages per phase; reversed on identical text when the prototype bank changed | Joint gate, 8/12 and 6/12 against ≥ 10/12 |
| [Lexical v3](results/p4-v3/README.md) | **0.5B**, ChatML | 5/12 per phase counting unresolved decisions as misses. Resolved decisions 5/6 early and 5/8 late. Paired contrasts 5/6 and 4/6 | 6/12; the same sense in both arms of all 18 pairs | Mainly the readout |
| [Clear syntax](results/syntax-v1-qwen15/README.md) (0.5B and 1.5B) | Native chat template | 1.5B raw margins correct in 70/96 semantic views and 35/48 yes/no views (73-80% per binary view) | Not fitted | A strict conjunctive gate (every view ≥ 0.35 nats, ≥ 10/12 pairs): 0/12 at both sizes |
| [Response readout](results/syntax-readout-v1-qwen15/README.md) | 1.5B, chat template | Likelihood answered 38/48 questions correctly, but only 2/6 complete pairs. Generation 0/6 is a parser artefact (24/24 unresolved) | — | Pair gate and parser coverage |
| [Routing v1.1](results/causal-role-routing-v1-1/README.md) | 1.5B, raw prefix | Calibration **31/32** | Moved under intervention | Causal switch 0/4: the intervention and bridge failed, not the answer channel |
| [Referent/payload v1](results/referent-payload-v1-resource2/README.md) | 1.5B, raw prefix, unprompted continuation | 15/32. Red-plus-blue mass had a median of about 0.11, with a red offset and first-colour primacy | 32/32 (a surface name-repeat cue could also do this) | Calibration: an unprompted colour continuation, not an answered question |

Corrected inference: the failures differ in kind. They include joint gates, readout invariance, strict conjunctive margins, parser coverage, a failed intervention and a lexical colour prior. Where answers were measured per question, the small checkpoints were moderately reliable, about 73-80% per binary view on clear syntax and better with order averaging. They were not reliable enough for the strict conjunctive gates. Readout adequacy on the 1.5B is untested beyond surface-cue classes. These records do not show that the answer channel is binding on the 1.5B, and they do not isolate capacity as a cause. Earlier records said as much: [qualification-evidence-map.md](qualification-evidence-map.md) says "no capacity-cause inference or size ladder", and the syntax result says the comparison does not isolate capacity.

## Literature on report capacity: corrected reading

Search and reading on 30 November 2026: one extended search; delegated full-text reading of three sources; and the critic's own reading of the arXiv HTML for 2611.15267, 2607.14111 and 2603.21396 (Macar: about the first 100k characters, figure values and appendix not read). No results were reproduced.

- **Hahami et al., [arXiv 2607.14111](https://arxiv.org/html/2607.14111).** The abstract says models "as small as 2B parameters introspect reliably well above chance", and that ability "generally increases with scale".
  - In §3, untrained Llama 3B localization peaks at about 65% and 8B at about 88%, against 20% chance. Gemma-4 E2B and E4B reach about 85-90% on strength comparison, against 50% chance.
  - Revision 1 quoted only the averages over all settings (9.6%, 14.4% and 16.8%), which inverts the headline.
  - Caveats: the "best" values are selected across settings, Table 2 prints 100.0 where the text says about 65% and 88%, and the trial denominators are inconsistent.
- **Macar et al., "Mechanisms of Introspective Awareness", [arXiv 2603.21396](https://arxiv.org/abs/2603.21396)** (ICML 2026). Omitted from revision 1, although Rubin cites it.
  - The OLMo-3.1-32B base model does not discriminate injected from control trials. After DPO it reaches TPR−FPR of +9.8 points, with an introspection rate of 3.5%.
  - The Gemma 3 27B base model has a 42.3% false-positive rate; the instruct model detects 10.8% of injections at α = 2 with 0% false positives.
  - Post-training matters at least as much as size. The paper states that code is released; its licence is unverified.
- **Rubin et al., [arXiv 2611.15267](https://arxiv.org/html/2611.15267).** The 89.6% answer on OLMo 3 32B base comes from a layer-0 injection at α = 4. That setting was chosen after inspecting the sweep, and a layer-6 injection gives 37.7%. The authors say localization success "need not imply broader access to the model's internal computation". No instruct checkpoint was tested.
- **[feliciachen01/Introspection](https://github.com/feliciachen01/Introspection).** Qwen2.5 0.5B-7B Instruct on Lindsey's open-ended notice-and-name task. The pooled result is at most 3 of 7,000 trials. The "0% [0, 13%]" interval is the best layer on a 25-concept held-out split. The grader agreed with hand labels at κ = 0.28, and the 7B model ran in 4-bit.
- **Previously recorded.** Ferrara's null at ≤ 14B (masked edits) and Pearson-Vogel's default-prompt null at 32B (0.3% vs 0.2%), which rises with an explanatory prompt.

Corrected reading: task format, elicitation and post-training appear to matter more than parameter count. Forced-choice localization succeeds at 3-8B; open-ended detection is weak even at about 30B. None of these works tests natural interpretive revision. Carrying a scale expectation from artificial, off-distribution injections over to on-distribution revision is not justified. At most, these papers indicate which **known-positive control** is plausible: forced-choice sentence localization with a published setting.

## Earlier rulings on larger checkpoints

- [p4-route-reassessment.md](p4-route-reassessment.md): reserve a larger model "until a capability screen specifies why it is needed"; do not introduce one "merely to obtain a positive result".
- [causal-reference-reassessment.md](causal-reference-reassessment.md): another larger checkpoint is a "prohibited ladder … Closed for now".
- [syntax-measurement-reassessment.md](syntax-measurement-reassessment.md): the frozen stopping rule forbids a ladder.

These rulings stand. They target rescuing frozen instruments by enlarging the model, and nothing here reopens a closed instance or reuses exposed material. A larger checkpoint may be qualified only after a capability screen on the current checkpoint, run on fresh material, specifies why one is needed. That is the process the first ruling prescribes.

## Recommended next step: one free, decision-carrying screen on the local 1.5B

Run a single prospectively frozen capability screen on Qwen2.5-1.5B-Instruct, locally and on fresh screen-only material, with three gates:

1. **Answer channel.** Clear-referent and clear-syntax known-answer questions. These are asked questions, not unprompted continuations, using the native chat template and forced choice. Material crosses attribute order, several attribute-value pairs (so that a single-word prior and primacy can be separated) and referent. Label order is counterbalanced. Whether order-averaging is allowed is fixed in advance, and the logical baselines (fixed label, first-mentioned, last-mentioned) are tabulated.
2. **Report comprehension.** Explicit change and no-change scenarios, with an uncertainty option, counterbalanced answer words and labels. The question is whether the model correctly says whether an explicitly described interpretation changed.
3. **Known-positive internal-report control.** Forced-choice sentence localization following Hahami and Rubin. Layer and strength are fixed in advance, with no sweep. It includes an uninjected sham baseline and a deliberately broken control, such as injection at the wrong position.

Thresholds are set from what the eventual report test needs, not inherited from the old conjunctive gates. The screen must fix in advance its item counts, chance values, branches for partial passes, and a stopping rule. All screen families are marked screen-only, excluded from later calibration or confirmation, and kept disjoint from any later report calibration.

Decision branches, fixed before scoring:

- **The 1.5B passes all three gates.** Building on this checkpoint is justified. Design a revision instrument whose gates match the screen's measured channel, with no capacity change.
- **It fails gate 3 or gate 1 under these clean conditions.** That supplies the specific reason the earlier ruling requires. Then prepare a costed screen on a larger checkpoint: in order of grounding, a 7-8B model (OLMo 3 7B, `allenai/Olmo-3-1025-7B`, which has training checkpoints and runs on a 24 GB GPU), then Gemma 3 27B IT (Macar's model; gated terms to check) or OLMo-3.1-32B-Instruct. OLMo-3-1125-32B base is used only to validate the gate-3 pipeline against Rubin's published setting.
- **It passes gates 1 and 3 but fails gate 2.** Redesign the wording of the report question once, on fresh material, before any model change.

Cost: no money. The screen needs one orchestrator-coordinated local RAM hold, of a size to be measured. It also validates the pipeline, so that any later rental runs only a frozen job.

Owner decision deferred: renting compute is a route commitment, not a single $30 item. Every later stage on a larger checkpoint (readouts, interventions, histories, reports, confirmation) would need paid compute, across many review-cycled instances. If the local screen points to a larger checkpoint, the request to the owner will include an order-of-magnitude envelope for the whole route, not just the screen.
