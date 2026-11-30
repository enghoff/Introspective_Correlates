# Route reassessment after the referent/payload calibration failure

30 November 2026. **Status: investigator proposal, pending independent criticism and an owner spending decision.** No model, material or criterion is selected for inference by this document. All closed instances stay closed.

## Question and decision

Is there any route on the current local checkpoint (Qwen2.5-1.5B-Instruct, CPU) that can reach the project's question? The question is whether a model's self-report causally tracks an independently measured interpretive revision. If not, what is the cheapest decisive test of a different route?

The decision this informs: whether to keep authoring instruments for the 1.5B checkpoint, or to qualify a different checkpoint first, which needs rented compute and therefore the owner's spending approval.

## The recurring pattern

Every instrument that needed the model's own answer to recover a clear, independently known interpretation has failed at that step. Readouts are mixed: they failed in the lexical instruments but separated the authored classes in routing and referent/payload. These are different tasks, interfaces and criteria, so the rows below are not pooled into a rate.

| Instance | What the answer channel had to do | Answer-channel outcome | Readout outcome |
|---|---|---|---|
| [Lexical v2](results/p4-v2/README.md) | Recover a known word sense | Joint recovery 8/12 early, 6/12 late, against ≥ 10/12; semantic questions disagreed on 6 passages before neutral correction | Missed 4 different passages; reversed on identical text when the prototype bank changed |
| [Lexical v3](results/p4-v3/README.md) | Recover an explicitly assigned sense | Behaviour 5/12 per phase (chance 50%) | 6/12 per phase; same probe sense across opposing truths in 18/18 pairs |
| [Clear syntax, 0.5B and 1.5B](results/syntax-v1-qwen15/README.md) | Answer clear-syntax comprehension pairs | 0/12 qualified pairs at each size, against ≥ 10/12 | Not fitted (comprehension gate first) |
| [Response readout](results/syntax-readout-v1-qwen15/README.md) | Answer by likelihood or generation | Likelihood 2/6, generation 0/6, against ≥ 5/6 | — |
| [Routing v1.1](results/causal-role-routing-v1-1/README.md) | Number agreement (calibration), then switch under intervention | Calibration passed 31/32; causal switch 0/4 against ≥ 3/4 | Moved under intervention, but behaviour did not follow |
| [Referent/payload v1](results/referent-payload-v1-resource2/README.md) | Name the colour of an explicitly named referent | 15/32 against ≥ 28/32: red offset +1.04 nats, first-colour primacy +1.37/+0.71, referent tracking only +0.23/+0.18 | 32/32 host-relative class (a surface name-repeat cue would also do this) |

The one behavioural success, number agreement in routing v1.1, is a surface agreement task. Tasks that need the model to answer *about* a meaning or a referent have not qualified on this checkpoint under any interface tried: raw continuation, likelihood, constrained generation or forced choice.

## Alternative explanations

- **The checkpoint is too small for answer-level semantic tasks.** This is supported by clear-text failures that need no intervention, and by the dominance of positional and lexical priors (red offset, primacy) over the named referent. A 0.5B to 1.5B comparison on syntax did not rescue it, but that comparison spans only one small step.
- **The interfaces were poor.** Most runs used raw prefixes without the chat template. This is untested for the referent task, but the response-format diagnostic closed generation and likelihood interfaces on syntax. Re-testing interfaces on this checkpoint without a model change would be the "tune until positive" pattern that AGENTS.md warns against.
- **The material was poor.** Six differently authored constructions across four families failed in the same way, which makes a single authoring flaw unlikely, though not impossible.
- **The readouts are surface classifiers.** This is likely for clear text, and it does not help: even a perfect readout needs a behavioural or report channel to agree with it.

## Bounded literature check on report capacity by model size

Search and reading on 30 November 2026. One extended web search, then full-text reading of the sections named below by a delegated reader. The sources were read, not reproduced. Pages were cut off in places, and the reader marked the parts it read only as summaries.

| Source and depth | Models | Finding relevant here | Terms |
|---|---|---|---|
| Rubin et al., [arXiv 2611.15267 v2](https://arxiv.org/html/2611.15267) (14 Nov 2026). Abstract and §§1–6 verbatim; appendices as summary only | OLMo 3 32B base (allenai/Olmo-3-1125-32B) and its training checkpoints; 7B in the appendix | Nine-sentence localization (chance 11.1%). At the released base the probe reached 99.1% and the model's own answer 89.6%. At 8.4B training tokens the probe was already 98.3% while the answer was at chance (11.1%). Probe-readable information precedes reportability. The authors note no causal link and limited reruns. | CC BY 4.0 |
| [feliciachen01/Introspection](https://github.com/feliciachen01/Introspection) README; date and authors not stated | Qwen2.5 0.5B, 1.5B, 3B, 7B Instruct (7B in 4-bit) | Concept injection: 0% success at every size (95% CI 0–13%) over 7,000 injected trials. Concept words appeared in output while the model denied noticing them. | No code licence stated |
| Hahami et al., [arXiv 2607.14111 v1](https://arxiv.org/html/2607.14111) (May 2026). Abstract, §§1–6 and Tables 2–3 | Llama 3.2 1B, 3B; Llama 3.1 8B; Gemma 4 | Untrained localization averaged 9.6%, 14.4% and 16.8% against 10% chance. Training raises it substantially. The training-free capacity of small models is weak. Trial denominators are inconsistent in the text. | CC BY 4.0 |
| Previously recorded in [novelty-challenge.md](novelty-challenge.md): Ferrara 2608.20569; Pearson-Vogel 2602.20031; Singh 2603.05414 | 8 open models ≤ 14B; Qwen2.5-Coder-32B; Qwen3-235B and Llama-3.1-405B | Ferrara found a null (AUROC about 0.5007) at ≤ 14B. Detection of prior injections in a 32B model rose sharply only with an explanatory prompt. Positive detection appeared at 235B–405B. | As recorded there |

Contrary and limiting evidence: none of these tests interpretive revision. All use artificial injections, and some positive results depend on prompting or graders. The literature does not show that a 32B model will report a revision. What it shows is that the 1.5B checkpoint is unlikely to support any untrained self-report, so a report-stage null on it would be uninformative under the study design's own rule ("low report comprehension … is inconclusive").

## Routes compared

| Route | Fit to the question | Cost | Disposition |
|---|---|---|---|
| A. More instruments on Qwen2.5-1.5B (CPU) | The answer channel fails on clear tasks, and the literature gives no expectation of untrained self-report at this size | Free | **Stop.** Further instruments here would be redesigns on a checkpoint that cannot reach the report stage |
| B. Qualify a ~32B open checkpoint first, on rented GPU | The literature shows report-level access to injected states at this scale (OLMo 3 32B base, Qwen2.5-Coder-32B with prompting). OLMo 3 publishes training checkpoints, which would allow a later comparison across stages | A single 80 GB GPU; estimate below | **Recommended**, subject to the owner's spending approval |
| C. A 7B–14B checkpoint | Literature nulls at ≤ 14B for untrained report (Ferrara; Qwen 7B 0%) | Cheaper GPU | Not preferred; at most a within-screen comparison point |
| D. Train the model to introspect (an IFT-style approach) | Changes the question from untrained access to trained access | Training compute | Out of scope without an owner decision to change the aim |

## Cheapest decisive next test (proposal)

The test is a **capability screen**, frozen before any output, on one rented 80 GB GPU. Its three gates must all pass before any revision instrument is authored for the checkpoint:

1. **Answer channel.** Fresh clear-referent and clear-syntax known-answer items, never exposed. They cross attribute order, attribute values (several colour and object pairs, so that a red-type prior and primacy can be separated) and referent, with chat-template forced choice. The logical baselines (fixed label, first-mentioned, last-mentioned) are fixed in advance.
2. **Report comprehension.** Explicit textual change and no-change scenarios with balanced labels, asking whether an interpretation changed. This is the study design's "calibrate that the model can understand these questions on explicit, independently known changes".
3. **Known-positive internal-report control.** A small reproduction of the published nine-sentence localization task on the same checkpoint, in our pipeline. This shows that internal-state report access exists for that checkpoint, rather than assuming it from a paper.

Candidates, to be verified for revision, licence and loader before freezing: OLMo 3 32B (Apache 2.0 per AllenAI; the base model is where the published positive was measured, and an instruct or chat variant needs checking), and Qwen2.5-32B-Instruct (Apache 2.0 per the Qwen2.5 report). The local Qwen2.5-1.5B-Instruct is run on the same chat-template items as an anchor, free.

Rough cost, an estimate rather than a measurement:

- **Compute and time.** 32B weights in BF16 are about 64 GB, needing one 80 GB GPU (A100 or H100 class). A screen of about 2,000 short forward passes plus a download of about 65 GB per model is roughly one to two GPU-hours per model.
- **Price.** At about $2–3 per GPU-hour on community clouds, two candidates would cost around $10–15. A cap of **$30** covers setup and one failed attempt.
- **Before committing.** Actual throughput will be measured on the first rental and the estimate revised before the full screen. Rental goes through the Perception orchestrator, which requires the owner's direct approval. A Linux GPU environment needs its own runner and resource guard; the frozen Windows-only guards are not reused.

Stopping rule: if no candidate passes all three gates, report that constraint to the owner as a bounded capability result, and do not lower the gates or move to a larger model automatically.

## What does not change

All closures, exposed material and frozen protocols are preserved. Nothing here reopens the referent/payload, mapped, lexical, syntax or routing instances. The study design's hypotheses and estimand are unchanged; only the checkpoint and the order of gates change (capability before instrument). This changes no project aim, but rented compute is a paid commitment and needs the owner's decision.
