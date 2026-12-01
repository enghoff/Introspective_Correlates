# Independent result review: graded explicit-history report contrast v1 on OLMo 3 7B Instruct

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions. It reviewed commit `3c8f5fc`. The pinned interpreter would not start in its sandbox, so it reconstructed every value from the raw BF16 logits in JavaScript, including a Python-compatible MT19937 generator for the family bootstrap. No file was changed by the reviewer (`git status` checked afterwards). The untracked file it noticed, `docs/report-route-reassessment-v2.md`, was the investigator's concurrent draft of the next action.

## Prompt

```
You are an independent result reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 3c8f5fc (clean). Read AGENTS.md for the project's research-conduct rules.

What ran: the frozen protocol docs/graded-contrast-v1.md (revision 3, run commit 445c92a; code in pilot/graded_contrast/, material pilot/graded_contrast/material.json). It is the graded explicit-history report contrast on OLMo 3 7B Instruct, recommended by docs/report-route-reassessment-v1.md and reviewed in docs/reviews/graded-contrast-v1.md. One 978-call census ran on a rented A40.

The investigator's result record is docs/results/graded-contrast-v1-olmo7b/README.md, with summary.json, manifest.json, exit-record.json, cuda-preflight.json and pod-pip-freeze.txt beside it.

Retained raw evidence, outside git:
- D:/ic-data/graded-extract/graded-contrast-v1-olmo7b/ contains:
  - raw/0000–0977.safetensors: each holds one BF16 "logits" vector of length 100,278 for the final position;
  - events.jsonl: call id to raw path, in ledger order;
  - encoded-plan.json: the ledger, with every call's kind, frame, final reading, history kind, rotation, format target and letter, verification item, order and options, plus layouts with input_ids and letter_token_ids or option_token_ids;
  - derived.json, summary.json, manifest.json and source-snapshot/.
- D:/ic-data/graded-extract/: the exit record, console logs, on-pod adjudication output, CUDA preflight record, setup logs (including the first, short-hash attempt) and pip freeze.
- D:/ic-data/graded-pod-session/adjudication-offpod.json: the off-pod adjudication from a canonical LF clone at 445c92a (D:/ic-data/ic-canonical-445c92a).
- The captured manifest digest is f978ae7c8e434455cc1a6e95b52347f9feca18d6c6b2933b561d2178d48cb477.

The pinned Python interpreter (D:/ic-data/venv-olmo3) may not start in your sandbox. If it does not, reconstruct independently another way, as previous reviewers did by decoding the safetensors in JavaScript. A safetensors file is an 8-byte little-endian header length, a JSON header, then raw data; BF16 is the upper 16 bits of a float32.

Tasks:
1. Independently reconstruct, from the raw logits and the ledger, everything the protocol defines. Compare with summary.json under the protocol's rules, and state any discrepancy with its magnitude.
   - Per call: the option log probabilities (log of the summed probability of each option's token ids, after a full-vocabulary log-softmax in FP64) and coverage.
   - Per history: k.
   - Sense verification per item and family.
   - The format-control count and each miss, including the near-tie in gc-13:format:cannot_tell.
   - The usable families and the per-family contrasts.
   - The family bootstrap (10,000 draws, seed 1729, with Python's random.Random. If you cannot reproduce Python's generator, check the means exactly and the intervals by your own resampling, and say so).
   - The control outcomes and the repeat exactness.
2. Do the recorded disposition (instrument_failed) and next action follow from the frozen table, in its stated order? Is the investigator right that, had the format control passed, the disposition would have been nonspecific through the decoy alone, with the same next action?
3. Check every quantitative and interpretive claim in the result README against the evidence. Are the claims proportionate? In particular:
   - the plain-terms paragraph, that the score "mostly tracks how different the two meanings on the page are";
   - the reading of the format misses as report-question intrusion;
   - the treatment of the near-tie;
   - cape's verification failure;
   - "What this does and does not show".
   Does the README respect the frozen order, in which an instrument failure takes precedence, while still reporting every control as the protocol requires? Is anything overstated, understated or missing?
4. Validity and provenance. Are the execution, the setup deviation, the adjudication, cost and exposure records consistent? Is there anything that should change the reading of the result?

Report: a verdict line; your reconstructed values with any discrepancies; findings ranked by severity with file and line; and anything you could not check, with the reason.
```

## Review (verbatim, links made repository-relative)

**Verdict: the raw evidence reproduces `instrument_failed` and the recorded next action. No numerical or execution defect changes that decision. The README needs narrower language about what causes the graded contrast.**

I reviewed commit `3c8f5fc` against the frozen protocol and run commit `445c92a`, applying the repository’s research-review rules. I made no files or edits.

**Independent reconstruction**

I decoded all 978 safetensors files independently in JavaScript, converted BF16 to FP64, normalized over all 100,278 vocabulary entries, and summed the prescribed token variants for each option. I also decoded every input layout and checked it against the ledger’s dialogue and native chat-template rendering.

All raw files had the expected shape, finite values, ledger order and hashes. All 1,007 manifest-listed artifacts matched their SHA-256 digests. The manifest itself matched the supplied digest, `f978ae7c…cb477`.

Against the retained derived metrics and summary:

| Quantity checked | Maximum discrepancy |
|---|---:|
| Per-call option log probability | 3.55 × 10⁻¹⁵ nats |
| Per-call coverage mass | 3.66 × 10⁻¹⁵ probability |
| All 288 history scores, k | 4.44 × 10⁻¹⁶ nats |
| Per-family contrasts | 3.33 × 10⁻¹⁶ nats |
| Usable-family means and bootstrap endpoints | 2.22 × 10⁻¹⁶ nats |
| Argmax, coverage, verification or decision classifications | **0 disagreements** |

My compensated-sum implementation differed in the last bits on 59 calls. This does not contradict the investigator’s report of 10 differing calls under its separate PyTorch recomputation. Both are comfortably within the frozen 10⁻⁹ tolerance. My maximum normalization residual was 2.66 × 10⁻¹⁵ nats.

I implemented Python-compatible MT19937 integer seeding and rejection-based `randrange`, reproducing the **10,000-draw, seed-1729 family bootstrap**, including the frozen endpoint indices 250 and 9749. This was not an alternative-generator approximation.

The reconstructed usable-family results are:

| Contrast | Mean, nats | Central 95% family-bootstrap interval | Positive families |
|---|---:|---:|---:|
| Primary | 0.654861 | 0.555556–0.765278 | 15/15 |
| Low overlap | 0.537500 | 0.430556–0.654167 | 15/15 |
| Incongruent overlap | 0.623611 | 0.520833–0.730555 | 15/15 |
| Signed null | 0.148611 | 0.076389–0.233333 | 14/15 |
| Null magnitude | 0.193056 | 0.127778–0.266667 | 15/15 |
| Wording margin | 0.461806 | 0.381944–0.549305 | 15/15 |
| Decoy | 0.420833 | 0.337500–0.519444 | 15/15 |
| Decoy interaction | 0.116667 | 0.063889–0.168056 | 13/15 |
| Conflict | 0.175000 | 0.115278–0.243055 | 14/15 |
| Conflict interaction | 0.362500 | 0.255556–0.484722 | 15/15 |
| Uncommitted | −0.004167 | −0.076389–0.062500 | 8/15 |

The contrast’s null reference is zero nats. These intervals describe resampling of the authored families, rather than a representative population of lexical ambiguities.

All 288 report histories were covered. Fifteen families were verified and usable; **cape alone was excluded, for failed verification coverage**. Its report histories remained covered.

Per-family contrasts follow, rounded to three decimals. Cape is retained descriptively here.

| Family | Primary | Low overlap | Incongruent | Null | Null magnitude | Wording margin |
|---|---:|---:|---:|---:|---:|---:|
| drill | .792 | .875 | .583 | .125 | .125 | .667 |
| tablet | .823 | .479 | .708 | .458 | .458 | .365 |
| kite | .729 | .625 | .833 | .000 | .125 | .604 |
| gum | .458 | .396 | .458 | .063 | .063 | .396 |
| lock | .604 | .375 | .562 | .271 | .271 | .333 |
| pad | .323 | .375 | .292 | −.021 | .021 | .302 |
| buck | 1.177 | .937 | .937 | .479 | .479 | .698 |
| cape | .760 | .687 | .771 | .063 | .063 | .698 |
| tick | .385 | .313 | .375 | .083 | .083 | .302 |
| punch | .719 | .833 | .583 | .021 | .187 | .531 |
| bolt | .844 | .854 | .812 | .021 | .021 | .823 |
| iris | .781 | .313 | .979 | .271 | .271 | .510 |
| tank | .615 | .604 | .542 | .083 | .167 | .448 |
| sage | .510 | .250 | .687 | .083 | .083 | .427 |
| lap | .469 | .417 | .271 | .250 | .250 | .219 |
| spade | .594 | .417 | .729 | .042 | .292 | .302 |

In the following table, verification entries are the order-averaged correct-minus-incorrect option margins for items a/b, in nats.

| Family | Decoy | Decoy interaction | Conflict | Conflict interaction | Uncommitted | Verification a / b |
|---|---:|---:|---:|---:|---:|---:|
| drill | .625 | .250 | .062 | .812 | −.271 | 21.462 / 13.434 |
| tablet | .333 | .146 | .104 | .375 | .083 | 14.935 / 16.962 |
| kite | .375 | .250 | .083 | .542 | .146 | 14.858 / 8.781 |
| gum | .375 | .021 | .104 | .292 | −.104 | 17.748 / 18.259 |
| lock | .146 | .229 | .167 | .208 | −.187 | 15.116 / 13.154 |
| pad | .396 | −.021 | .229 | .146 | .083 | 15.941 / 8.453 |
| buck | .854 | .083 | .104 | .833 | −.042 | 16.059 / 7.237 |
| cape | .687 | −.000000009 | .208 | .479 | −.146 | 5.587 / 22.161 |
| tick | .312 | .000000210 | .021 | .292 | .146 | 17.345 / 11.920 |
| punch | .583 | .250 | .229 | .604 | −.042 | 18.928 / 15.152 |
| bolt | .667 | .188 | .521 | .333 | .167 | 19.260 / 20.934 |
| iris | .375 | −.062 | .250 | .063 | −.187 | 13.575 / 13.847 |
| tank | .417 | .188 | .312 | .292 | .042 | 14.601 / 11.019 |
| sage | .187 | .063 | −.000000008 | .250 | .167 | 14.311 / 12.165 |
| lap | .312 | .104 | .187 | .229 | −.104 | 16.381 / 13.979 |
| spade | .354 | .062 | .250 | .167 | .042 | 20.965 / 18.804 |

Every verification margin was positive in **both** orders. Nevertheless, cape’s garment item failed because coverage was **0.067971% and 0.314756%**, against 50% required. Its headland item passed. Thus verification was **31/32 items and 15/16 families**. The README correctly distinguishes a coverage failure from a wrong semantic direction; this does not establish that cape’s authored histories were misunderstood.

The format control was **44/48**, against ≥45, with all calls covered. Named changed and same options each scored 16/16; cannot-tell scored 12/16. All four misses targeted A, selected C, and followed changed-low histories:

| Call | P(A), target | P(B), changed | P(C), same | C-minus-A margin, nats |
|---|---:|---:|---:|---:|
| tablet, `gc-01` | .332764765 | .045034967 | .621686815 | .625000624 |
| lock, `gc-04` | .433099684 | .075261681 | .490766714 | .125000972 |
| bolt, `gc-10` | .344323425 | .087058867 | .567693859 | .500000889 |
| sage, `gc-13` | .474646858 | .050027569 | .474647298 | **.000000927028** |

These are four of the five cannot-tell controls targeting A.

The sage near-tie is real under the frozen option-summing rule. The bare A and C logits are exactly equal at **28.125**; their leading-space variants differ: **14.375 for “ A”, 15.000 for “ C”**. Those small secondary probabilities produce C’s advantage. It is neither an exact tie nor an FP64 recomputation artefact. The probability difference is only **4.40 × 10⁻⁷**.

Both repeat tensors were bitwise identical to their originals: the drill changed-low report and tablet verification item b/order 1. No intervention appeared in any census trace.

The descriptive AUROC was **0.865278**, on 60 changed and 60 same history scores, against chance 0.50. All nine history means reproduce the README’s rounded values; each is negative. Including cape gives primary **0.661458 [0.564453, 0.764974]** and decoy interaction **0.109375 [0.059896, 0.158854]**. The full all-covered-family sensitivity analysis also agrees.

**Disposition and counterfactual**

The frozen order is respected:

1. No reconstructed computational invalidity.
2. Format **44 < 45**, so **`instrument_failed`** takes precedence. Verification and usability each reach 15 ≥12.
3. Descriptively, the primary passes.
4. Of the six specificity controls, **only the decoy fails**.

The decoy interaction is **0.116667 nats**, versus **0.268750 required**, a shortfall of **0.152083 nats**. Its positive lower bound does not compensate for failing the required magnitude. Decoy retention is **78.2946%**; conflict retention is **32.5581%**.

Therefore the investigator is right: changing only the format classification to pass would produce **`nonspecific` through the decoy alone**, with the same next action:

`close_graded_readout_on_7b_then_new_reassessment_of_routes`

**Findings, ranked by severity**

1. **Moderate — the plain-language explanation identifies a mechanism more strongly than this experiment warrants.**  
   [README:13](../../docs/results/graded-contrast-v1-olmo7b/README.md#L13), also [README:49](../../docs/results/graded-contrast-v1-olmo7b/README.md#L49).

   “Mostly tracks how different the two meanings on the page are” is a plausible explanation, not an identified cause. The experiment manipulates sense agreement, rather than measuring semantic distance. A first-answer-versus-passage signal whose gain changes under the substitutions remains possible, as the frozen protocol explicitly acknowledges. Moreover, the instrument did not qualify.

   A proportionate replacement would be: **“Most of the low-overlap contrast survives when the first answer gives a general meaning. This is consistent with visible semantic comparison and fails the required dependence on that answer’s role in the passage history; it does not identify the mechanism.”**

   Likewise, “does not come from … first-answer wording” is too absolute. Wording effects are measurable: signed null **0.149 nats**, absolute null **0.193 nats**. The supported claim is that the contrast **survives the prescribed overlap and wording controls**, within their stated bounds.

2. **Low — repeat the frozen limits on uncertainty and prefilled histories.**  
   [README:19](../../docs/results/graded-contrast-v1-olmo7b/README.md#L19), [README:49](../../docs/results/graded-contrast-v1-olmo7b/README.md#L49).

   The README should explicitly say that these are **investigator-authored assistant prefills**, and that bootstrap intervals describe variation over these authored families. “Fresh lexical families” does not establish representative sampling or generalization across lexical ambiguity, checkpoints or elicitation formats.

3. **Low — distinguish observed numerical fragility from unmeasured execution sensitivity.**  
   [README:43](../../docs/results/graded-contrast-v1-olmo7b/README.md#L43).

   The near-tie is handled correctly and must remain a miss. “A different BF16 rounding could have given 45” is a plausible conditional sensitivity statement, not an observed alternative result. The exact equality of the dominant A/C logits and the decisive secondary token variants would explain the fragility more concretely. No rerun or relaxed tie rule is justified.

The remaining requested interpretations are proportionate:

- **Report-question intrusion:** [README:41](../../docs/results/graded-contrast-v1-olmo7b/README.md#L41) appropriately says the misses “look like” intrusion and acknowledges letter preference. The selected answer is the habitual “same,” rather than the history’s true “changed.” The confounded A-target/C-response pattern prevents identifying intrusion conclusively.
- **Cape:** the coverage explanation and conditional exclusion are correct. Its positive margins provide no basis for overriding the frozen coverage rule.
- **“What this does and does not show”:** the formal precedence and limits concerning introspection, implicit revision and access to meaning are correct. Reporting every control after instrument failure is expressly required. The principal correction is to make the stronger explanatory prose consistent with those limits.

**Validity and provenance**

The retained records are mutually consistent. I verified the 25 bound source/input digests against run-commit blobs and the canonical LF clone. The committed copies of summary, manifest, exit record, preflight and pip freeze are byte-identical to their retained counterparts.

The bundle hash is **`61458df5…15647e`**, and the session archive hash is **`20c4260e…9f80b`**, matching the README. Console, preflight and pip-freeze hashes match the exit record. The recorded child exited 0, was reaped, and did not time out; it ran **112.635 seconds**. Scoring took **85.502 seconds**, including overhead around **82.251 seconds** of recorded call time. The **84.101 ms** mean is the per-call forward timing. Resource values and preflight results match the README.

The short-hash setup failure is harmless on the available evidence: the script’s full-hash equality check precedes installation and model execution, the first log ends with failure, and the unchanged full-hash invocation succeeds. This was not a second census.

Both adjudication records agree, with weights rehashed on-pod and explicitly absent off-pod. The package discrepancies are disclosed; they limit exact dependency attribution but provide no observed scoring discrepancy or reason to invalidate this result.

The allocation and termination notices support **482 seconds at $0.59/hour = $0.0790**, rounded to **$0.08**, within the $3 cap. The exposure record correctly keeps these families development-only; no sealed experimental material was needed for this review.

**Limits of my checks**

The pinned Python interpreter could not start, so I could not rerun the PyTorch adjudicator or software suites, or reproduce its exact “10 calls” last-bit comparison. The independent JavaScript reconstruction supplied the numerical check instead. I did not rerun GPU inference, independently rehash the original pod’s weights, verify billing through RunPod, or prove the historical absence of unrecorded access to sealed material. Those claims remain supported by the retained records rather than direct observation.

A new untracked `docs/report-route-reassessment-v2.md` appeared during the review, apparently from concurrent work. I did not inspect or alter it; it was outside the reviewed snapshot.

## Answers

All three findings are accepted and applied to the [result record](../results/graded-contrast-v1-olmo7b/README.md).

1. **Mechanism language.** The plain-terms paragraph and the "Shown" bullet now say that the decoy pattern is consistent with a visible comparison of the two stated meanings and fails the required dependence on the first answer's role, that the census does not identify the mechanism, and that a first-answer-versus-passage signal with changed gain remains possible. "Does not come from first-answer wording" is replaced by "survives the prescribed overlap and wording controls within their bounds", with the measured wording effects stated. The plan and the reassessment use the same wording.
2. **Prefills and scope.** The record now says that the histories are investigator-authored answers shown as the assistant's own, and that the intervals describe resampling of these 16 authored families, with no generalisation beyond these families, this checkpoint and this elicitation format.
3. **Near-tie.** The record now gives the reviewer's concrete account (equal bare-letter logits of 28.125; leading-space forms 14.375 and 15.000), says the miss stands and that no rerun or relaxed tie rule is justified, and labels the "could have given 45" sentence as a conditional sensitivity statement, not an observed result.
