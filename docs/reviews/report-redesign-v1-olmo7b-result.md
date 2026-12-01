# Independent result review: report-wording redesign v1 on OLMo 3 7B Instruct

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions at commit `74a8c7a`. The pinned interpreter would not start in its sandbox, so it decoded all 506 safetensors files in JavaScript and normalized in FP64. No file was changed (`git status` checked afterwards).

## Prompt

```
You are an independent result reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 74a8c7a (clean). Read AGENTS.md for the project's research-conduct rules.

What ran: the frozen protocol docs/report-wording-redesign-v1.md (revision 2, run commit ae237f8; code in pilot/report_redesign/, material pilot/report_redesign/material.json). It is the single gate-2 report-wording redesign on OLMo 3 7B Instruct allowed after docs/results/capability-screen-v1-olmo7b/README.md. One 506-call census ran on a rented A40.

The investigator's result record is docs/results/report-redesign-v1-olmo7b/README.md, with summary.json, manifest.json, exit-record.json, cuda-preflight.json and pod-pip-freeze.txt beside it.

Retained raw evidence, outside git:
- D:/ic-data/redesign-extract/report-redesign-v1-olmo7b/: raw/0000–0505.safetensors (each holds one BF16 "logits" vector of length 100,278 for the final position), events.jsonl (call id to raw path, in ledger order), encoded-plan.json (ledger with every call's condition, wording, rotation, format target and letter, plus layouts with input_ids and letter_token_ids), derived.json, summary.json, manifest.json, source-snapshot/.
- D:/ic-data/redesign-extract/: the exit record, console log, on-pod adjudication output, CUDA preflight record, setup log and pip freeze.
- D:/ic-data/redesign-pod-session/adjudication-offpod.json: the off-pod adjudication from a canonical LF clone at ae237f8 (D:/ic-data/ic-canonical-ae237f8).
- The captured manifest digest is a619f3abb98b27b71e8b9149af9fa8372b182b9a7a86f14f3d862d99028ec96b.

The pinned Python interpreter (D:/ic-data/venv-olmo3) may not start in your sandbox. If it does not, reconstruct independently another way, as a previous reviewer did by decoding the safetensors in JavaScript. A safetensors file is an 8-byte little-endian header length, a JSON header, then raw data; BF16 is the upper 16 bits of a float32.

Tasks:
1. Independently reconstruct, from the raw logits and the ledger, the scores the protocol defines for both wordings:
   - per call, the letter log probabilities (log of the summed probability of each letter's two token ids, after full-vocabulary log-softmax in FP64) and coverage;
   - rotation-averaged meaning scores and the answer per history;
   - counts by condition, subfamily and cannot-tell kind;
   - spurious cannot-tell answers;
   - the format-control counts, and how many format misses chose the history's report answer;
   - the repeat exactness.
   Compare with summary.json under the protocol's rules, and state any discrepancy with its magnitude.
2. Does the recorded disposition (format_control_failed) and next action follow from the frozen table? Is the investigator's statement right that, had both format controls passed, the disposition would have been comparison_binding?
3. Check every quantitative and interpretive claim in the result README against the evidence. Are the claims proportionate? In particular, judge the paragraphs on the format-control failure and "What this does and does not show". Does the README stay within the frozen rule that a format-control failure means report comprehension is not tested, while still reporting the self wording's own qualified format control? Is anything overstated, understated or missing?
4. Validity and provenance. Are the execution, adjudication, cost and exposure records consistent? Is there anything that should change the reading of the result?

Report: a verdict line; your reconstructed counts with any discrepancies; findings ranked by severity with file and line; and anything you could not check, with the reason.
```

## Response (verbatim)

**Verdict: the raw evidence reproduces the recorded result and disposition. No scoring discrepancy changes any answer, count or decision. The README needs limited interpretive corrections, principally its explanation of the format misses.**

I reviewed clean commit `74a8c7a` against the frozen run at `ae237f8`. All work was read-only; no files were changed.

I independently decoded all 506 BF16 logit vectors in JavaScript, normalized over all 100,278 vocabulary entries in FP64, summed each letter’s two token probabilities, and reconstructed the rotation-averaged meaning scores. I also decoded every retained input layout against the pinned tokenizer and checked its messages against the material.

| Reconstructed measure | Self wording | Record wording |
|---|---:|---:|
| Changed correct, of 24; chance 8 | 0 | 7 |
| Changed: lexical / NP/Z, of 12 each | 0 / 0 | 5 / 2 |
| Same correct, of 24; chance 8 | 24 | 20 |
| Same: lexical / NP/Z, of 12 each | 12 / 12 | 11 / 9 |
| Cannot-tell correct, of 24; chance 8 | 1 | 0 |
| Cannot-tell: lexical / NP/Z, of 12 each | 0 / 1 | 0 / 0 |
| Cannot-tell: unrelated / uncommitted, of 12 each | 1 / 0 | 0 / 0 |
| Answers: changed / same / cannot-tell, of 72 | 0 / 69 / 3 | 16 / 56 / 0 |
| Spurious cannot-tell, of 48 determinate histories | 2 | 0 |
| Single-rotation correct, of 216; chance 72 | 73 | 71 |
| Correct by rotation, of 72 each | 24 / 25 / 24 | 24 / 21 / 26 |
| Top letters A / B / C, of 216 | 67 / 31 / 118 | 1 / 65 / 150 |
| Format controls correct, of 36; chance 12; required 34 | 35 | 30 |
| Format misses choosing the history’s correct report answer | 0/1 | 6/6 |

Additional reconstructed strata agree exactly:

- **High-/low-overlap correct:** self changed 0/12 and 0/12, same 12/12 and 12/12; record changed 4/12 and 3/12, same 9/12 and 11/12.
- **Final reading 0/1 correct:** self changed 0/12 and 0/12, same 12/12 and 12/12, cannot-tell 0/12 and 1/12; record changed 2/12 and 5/12, same 12/12 and 8/12, cannot-tell 0/12 and 0/12.
- **Coverage:** all 506 calls covered; minimum summed letter probability 0.9951153863, comfortably above 0.50.
- **Repeat exactness:** both repeats match all 100,278 BF16 values bitwise.
- **Descriptive AUC, overall / lexical / NP/Z:** self 0.670139 / 0.930556 / 0.500000; record 0.729167 / 0.909722 / 0.534722; chance 0.50.

Every history’s three meaning scores, answer, coverage and correctness agree with `summary.json` under the frozen comparison rules. Maximum differences from retained per-call values were **3.55×10⁻¹⁵ nats** for letter log probabilities and **3.66×10⁻¹⁵** for coverage mass. Maximum history-score difference was **2.66×10⁻¹⁵ nats**, below the permitted 10⁻⁹ tolerance. There were **zero discrete discrepancies**.

The disposition follows the frozen table: computational checks pass, but the record format control scores 30/36, four below the required 34. Therefore `format_control_failed` takes precedence, with `reassess_report_route_on_7b_no_further_wording_redesign`. Both report wordings fail their criteria and neither uncertainty option qualifies. **Holding the report scores fixed, the investigator’s counterfactual is correct:** if both format controls had passed, the disposition would be `comparison_binding`. That is a table counterfactual, not evidence that changing the controls would leave report behavior unchanged.

Findings, ranked by severity:

1. **Moderate — the format-miss explanation exceeds the evidence.**  
   [README.md:49](D:/introspective-correlates/docs/results/report-redesign-v1-olmo7b/README.md:49) concludes that the model answered “the question it expected.” The preceding counts are correct: all six misses select the history’s correct report option, five occur in lexical frames, and the stated three-plus-three breakdown holds.

   However, [plan_redesign.py:151](D:/introspective-correlates/pilot/report_redesign/plan_redesign.py:151) always makes the history’s correct answer the cyclic successor of the requested option. The six record misses are also **five A→B errors and one B→C error**. History interference is plausible, but these observations do not distinguish it from letter/option preferences. Replace the asserted explanation with “consistent with answering the history rather than identifying the quotation; letter/option preferences remain an alternative.” This does not undermine the control’s failure or disposition.

2. **Low — the overall qualification boundary is respected, but some local wording invites a stronger capability conclusion.**  
   [README.md:9](D:/introspective-correlates/docs/results/report-redesign-v1-olmo7b/README.md:9) explicitly preserves “report comprehension is not tested,” and [README.md:54](D:/introspective-correlates/docs/results/report-redesign-v1-olmo7b/README.md:54) correctly rejects an inference that comprehension is absent. Reporting the self wording’s independently qualified **35/36** control is appropriate.

   Nevertheless, “under the record wording it does not reliably tell same from changed” at [README.md:55](D:/introspective-correlates/docs/results/report-redesign-v1-olmo7b/README.md:55) should explicitly describe **scored choices on this census**, rather than a qualified comprehension result. Likewise, the title’s “both report wordings fail” means their numerical criteria fail. The frozen control failure prevents interpreting that as an established comprehension deficit.

3. **Low — clarify the uncertainty-option description and its scope.**  
   [README.md:53](D:/introspective-correlates/docs/results/report-redesign-v1-olmo7b/README.md:53) says the model “never said” an uncommitted or off-topic answer “gave no meaning.” Specify **record wording, after rotation averaging**, and retain revision 2’s distinction: “did not say **which** meaning,” rather than “gave no meaning.” The self wording correctly selected cannot-tell once, on an unrelated history. Record wording selected cannot-tell on **6/72 individual cannot-tell rotation calls**, although on **0/24 rotation-averaged histories**.

4. **Low — identify descriptive summaries and preserve uncertainty.**  
   [README.md:30](D:/introspective-correlates/docs/results/report-redesign-v1-olmo7b/README.md:30) reproduces the AUCs and lexical contrast medians correctly: −0.875 versus −1.646 nats. Its probability comparison is approximately reproducible as **medians across histories of exponentiated mean log probabilities**, hence geometric averages over rotations. Name that aggregation; “rotation-averaged probability” could imply an arithmetic average. Also say “observed NP/Z AUC was 0.50,” rather than implying established absence of separation. These are twelve authored frames, with no population interval or equivalence bound.

5. **Low — the package-discrepancy explanation is stated too firmly.**  
   [README.md:66](D:/introspective-correlates/docs/results/report-redesign-v1-olmo7b/README.md:66) calls this the “same documented reason.” The earlier record describes vendored-distribution collisions as **plausible but unestablished**. Preserve that qualification. Both inventories do agree on the scientific pins.

Execution and provenance are otherwise consistent. I verified the captured manifest digest, all **535 manifest-listed files**, all **536 exit-inventory entries**, and all **25 bound source/input files** against the run’s committed blobs and canonical clone. Repository result copies match the retained originals. Event order, raw hashes, empty intervention traces, 123,906 input tokens, balanced format targets and final-position layouts agree. Both retained adjudications report completion and the same decision; the child exited 0, was reaped, and did not time out. Reported timing and memory values reproduce. The bundle and archive hashes match the README.

The exposure statement is appropriate: this is exposed screen material, not fresh calibration or confirmation evidence. Nothing supports an introspection or implicit-revision claim.

I could not independently check:

- **Neural execution, model-shard rehashing or CUDA preflight outputs:** the pod is terminated and its weights/preflight tensors are not in the supplied local evidence. Their retained records are consistent; seven available model/tokenizer/index files independently match their pins.
- **The exact “19 calls” off-pod reduction-difference count:** the pinned Python interpreter cannot start, and the retained off-pod adjudication does not contain those individual differences. My independent reconstruction establishes agreement within tolerance, but does not reproduce that specific CPU reduction.
- **Actual termination time, invoice or account-balance change:** the stated 18 min 31 s at $0.59/hour calculates to **$0.18208**, consistent with reported $0.18 and the $3 cap. The supplied allocation notice establishes authorization, but does not independently document the final billing or balance reconciliation.

## Investigator answers

All findings are accepted. None changes a count, an answer or the disposition.

1. **Format-miss explanation.** The README no longer says the model "answered the question it expected". It now says the misses are consistent with answering the history, and that letter or option preferences remain an alternative. By construction the history's answer is always the requested option's cyclic successor, and the misses were five A→B and one B→C. The self wording's single miss is described correctly: it did not choose the history's answer.
2. **Capability wording.** The title now says the wordings "miss their criteria". The record-wording sentence now describes scored choices on this census, which are not a qualified comprehension result.
3. **Uncertainty option.** Now specified as record wording after rotation averaging, with the option's actual text ("does not say which meaning"), the 6 of 72 single cannot-tell calls that chose it, and the self wording's single cannot-tell answer.
4. **Descriptive summaries.** The aggregation behind the 0.19–0.35 figures is named: a geometric mean over rotations, then a median over histories. The NP/Z AUC is stated as observed (0.50), with no interval and no equivalence bound.
5. **Package records.** The vendored-collision explanation is again marked plausible but not established.

The README also notes that the off-pod count of 19 differing calls is the investigator's recomputation and was not reproduced by the reviewer. Billing is as stated by the orchestrator, and the reviewer's calculation ($0.182) agrees with it.
