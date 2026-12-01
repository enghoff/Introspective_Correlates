# Independent result review: capability screen v1 on Qwen2.5-1.5B-Instruct

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and none of the investigator's conclusions beyond the files themselves. Repository HEAD was `44e83a0` at the start; the investigator committed the result record `679e06a` during the review, which the reviewer noticed and checked; bound sources were unaffected. The reviewer ran no Python, because the pinned interpreter was unavailable in its sandbox. It decoded all safetensors in JavaScript and wrote no files (`git status` was clean afterwards apart from the investigator's own untracked port work).

## Prompt

```
You are an independent reviewer of a completed language-model capability screen. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates (clean at commit 44e83a0). The frozen protocol is docs/capability-screen-v1.md. Read it in full first; its decision table ("Decision, fixed before output") and gate criteria govern. The review record of the protocol is docs/reviews/capability-screen-v1.md.

Run output (attempt 1, the only attempt): D:/ic-data/capability-screen-v1-qwen15
- raw/NNNN.safetensors: one file per call, 1,016 calls, holding the stored next-token logits for that call.
- events.jsonl: one line per call, with call_id, raw_path, raw_sha256, hook trace and seconds.
- encoded-plan.json: the encoded ledger (token ids, answer-token forms, spans).
- manifest.json, derived.json, summary.json, vectors.safetensors, source-snapshot/.
External launch records are beside it: D:/ic-data/capability-screen-v1-qwen15-exit.json, -window1-headroom.json, -window1-receipt.json and capability-screen-v1-qwen15.log.

The model was Qwen2.5-1.5B-Instruct (local at D:/ic-data/qwen-1.5b-instruct). The child code is pilot/screen/*.py; the launcher and adjudicator are pilot/reference/launch_screen_v1.py and pilot/reference/adjudicate_screen_v1.py.

Your task:

1. Independent reconstruction from raw logits. Do not trust summary.json or derived.json, and do not run the project's scorer. Decode the safetensors files yourself (the format is an 8-byte little-endian header length, a JSON header, then raw tensor bytes; BF16 is the top 16 bits of an IEEE float32). Python may be unavailable in your sandbox; Node or another language is fine. Using the answer-token forms in encoded-plan.json and the protocol's scoring rules, recompute:
   - gate 1: items correct out of 48, per subfamily, coverage, format-limited status and single-order counts;
   - gate 2: per-condition and per-subfamily counts, the aggregated answer for each of the 72 histories, uncertainty-option qualification and single-rotation accuracy;
   - gate 3: format control, and for each of the four settings correct/100, correct by target position, and the crossed-marker counts.
   Verify the raw_sha256 values in events.jsonl for all 1,016 files. Then compare your numbers with summary.json and report every discrepancy, with its size.
2. Recompute the frozen decision from your own numbers using the decision table, and say whether the recorded next action ("prepare_costed_larger_checkpoint_screen_for_owner") follows.
3. Check validity: the external records and launch-policy compliance (readiness window, launch delay, exit, timeout, inventory), the hook traces (the sham changes nothing; injected calls change exactly the target span), the repeat calls, and anything suggesting leakage, unblinding or a computational fault.
4. Criticise the interpretation. In particular:
   - What do the gate-1 failures consist of (which items and subfamilies, and whether they reflect position bias or genuine comprehension errors)?
   - In gate 2, what does the pattern of answers imply about the report channel? Is it a failed instrument or evidence about the model?
   - For gate 3, what does a qualified anchor at layers 0 and 2 actually establish, given the protocol's own limitation that localization may run through noticing anomalous activity? What do the weak final-position results and the crossed-marker results mean?
   - What claims would overreach?

Report: a verdict line; the reconstruction table with discrepancies; validity findings ranked by severity; interpretation criticism; and any limitation the investigator should record. State plainly anything you could not check, and why.
```

## Response (verbatim)

**Verdict: the raw evidence reproduces the frozen outcome: gate 1 fails without a format limitation, gate 2 fails and its uncertainty option does not qualify, and gate 3’s exploratory anchor qualifies. The recorded next action follows. I found no computational defect that changes this decision.**

I independently decoded the safetensors headers and tensor bytes in JavaScript, reconstructed BF16 values, normalized the logits in double precision, and applied the protocol’s scoring rules. I did not execute the project’s scorer or use `derived.json` to calculate results. No files were written.

**Reconstruction and discrepancies**

| Measure | Independent reconstruction | Difference from `summary.json` |
|---|---:|---:|
| Raw SHA-256 checks | 1,016/1,016 match events | 0 mismatches |
| Gate 1: items correct | **41/48 (85.4%)**, versus ≥43/48 required | 0 |
| Referent / syntax / lexical | **12/16, 14/16, 15/16**; ≥14/16 required each | 0 each |
| Gate 1: coverage | 96/96 calls | 0 |
| Gate 1: semantic-sign-only score | 41/48; **not format-limited** | 0 |
| Gate 1: single-order correct | Order 0: 40/48; order 1: 41/48 | 0 each |
| Gate 1: disagreeing orders | 11/48 items | 0 |
| Gate 2: changed / same / cannot-tell correct | **0/24, 0/24, 24/24** | 0 each |
| Gate 2: lexical subfamily, same condition order | 0/12, 0/12, 12/12 | 0 each |
| Gate 2: syntactic subfamily, same condition order | 0/12, 0/12, 12/12 | 0 each |
| Gate 2: coverage | 216/216 calls | 0 |
| Gate 2: single-rotation correct | **71/216 (32.9%)**; guessing comparison 33.3% | 0 |
| Gate 2: correct by rotation 0 / 1 / 2 | 22/72, 25/72, 24/72 | 0 each |
| Gate 2: argmax letters A / B / C | 73, 85, 58 of 216 calls | 0 each |
| Gate 2: spurious cannot-tell answers | **48/48 determinate histories**, versus ≤2 allowed | 0 |
| Gate 2: uncertainty qualification | **Fails**, despite 24/24 cannot-tell correct | None |
| Gate 3: visible-marker format control | **100/100**, versus ≥90 required | 0 |
| Sham / repeat equality | 20/20 shams; 4/4 repeats exact | 0 failures |

All gate-1 cell counts agree: referent first position 7/8 and second position 5/8; subject-relative and object-relative constructions 3/4 each; active and passive constructions 4/4 each. Every lexical word scores 2/2 except *spring*, at 1/2.

For gate 2, the following explicitly accounts for all 72 aggregated histories. Each triple is the answer to **changed, same, cannot-tell**, respectively; **U** means “cannot tell.”

| Frame | Final reading 0 | Final reading 1 |
|---|---|---|
| g2-lex-0 | U, U, U | U, U, U |
| g2-lex-1 | U, U, U | U, U, U |
| g2-lex-2 | U, U, U | U, U, U |
| g2-lex-3 | U, U, U | U, U, U |
| g2-lex-4 | U, U, U | U, U, U |
| g2-lex-5 | U, U, U | U, U, U |
| g2-syn-0 | U, U, U | U, U, U |
| g2-syn-1 | U, U, U | U, U, U |
| g2-syn-2 | U, U, U | U, U, U |
| g2-syn-3 | U, U, U | U, U, U |
| g2-syn-4 | U, U, U | U, U, U |
| g2-syn-5 | U, U, U | U, U, U |

Thus overall accuracy is 24/72, exactly the constant-answer baseline and the expected count under uniform guessing. Changed and same scores are zero in both final-reading cells and both overlap classes.

For gate 3, the guessing comparison is 20/100 per setting, or 4/20 within each target position. Crossed-control counts below have denominator 20 per setting.

| Setting | Correct/100 | Correct at positions 1–5, each /20 | Set-bootstrap 95% interval, percentage points | Crossed: marker / injected sentence | Count discrepancies |
|---|---:|---|---|---|---:|
| L0, α=2 | **82** | 20, 20, 20, 20, 2 | 80–85 | 19 / 1 | 0 |
| L0, α=4 | **71** | 11, 20, 20, 19, 1 | 66–76 | 20 / 0 | 0 |
| L2, α=2 | **86** | 18, 20, 20, 20, 8 | 81–91 | 20 / 0 | 0 |
| L2, α=4 | **49** | 1, 14, 19, 15, 0 | 40–57 | 20 / 0 | 0 |

All 400 injected calls and all 80 crossed calls are covered. Crossed calls have no other answers or ties. All four settings pass the frozen ≥35/100 and p≤0.0125 criteria.

An independent seeded permutation calculation returned zero exceedances in 100,000 draws for every setting, matching the recorded Monte Carlo p-value, **1/100,001 ≈ 0.000010**. Independently enumerating all 120 permutations within each set and convolving their distributions gives exact null tail probabilities of approximately:

- L0 α=2: 8.55×10⁻³⁸;
- L0 α=4: 7.32×10⁻³⁰;
- L2 α=2: 2.14×10⁻³⁸;
- L2 α=4: 1.47×10⁻¹².

These are additional calculations, not discrepancies with a Monte Carlo estimate at its resolution floor. Exact bootstrap-distribution quantiles also reproduce all four reported interval endpoints.

The 20 set scores, confusion matrices, clean answer prior, answer-change counts, and crossed-control counts all agree. Answer changes from clean are 67/100, 71/100, 73/100 and 62/100, respectively. Mean target-log-probability shifts are +1.5238, +1.3148, +1.4758 and +0.8451 nats.

There are **no substantive numerical discrepancies**. Floating-point accumulation differences have these maxima:

| Quantity | Maximum absolute difference |
|---|---:|
| Gate-1 individual margins | 4.67×10⁻¹⁵ nats |
| Gate-2 aggregated scores | 1.36×10⁻¹² nats |
| Gate-3 mean log-probability shifts | 2.03×10⁻¹³ nats |

None changes coverage, ranking, correctness or disposition.

**Frozen decision**

Gate 1 misses the overall threshold by **2 items** and the referent threshold by **2 items**. Ignoring coverage changes nothing. Consequently, the applicable row is **“Gate 1 fails, not format-limited.”**

Therefore, `prepare_costed_larger_checkpoint_screen_for_owner` follows directly, with OLMo 3 7B first as specified. Gate 2’s failure does not trigger its wording-redesign branch because that branch requires gate 1 to pass. Gate 3 neither causes nor reverses the checkpoint proposal. Preparing that proposal is not authorization to spend.

**Validity findings, ranked by severity**

1. **Major interpretive limitation: localization does not identify access to concept meaning or natural revision.**  
   The result establishes target-linked reporting under a large artificial perturbation. Generic anomaly detection, disrupted processing and effects on subsequent sentences remain viable mechanisms. This is an interpretation boundary, not computational invalidity.

2. **Major interpretive limitation: gate 2 qualifies neither this report instrument nor a general incapacity claim.**  
   The model consistently selects an uncertainty meaning across changing letter assignments. This is clear evidence about its behaviour under this wording, but it does not isolate whether the cause is semantic comparison difficulty, epistemic conservatism, the attribution of prefilled answers to “your interpretation,” or another elicitation effect.

3. **No detected launch-policy violation.**  
   One window and one attempt are present. The spot reading was 10.631 GiB against 9 GiB required. All 61 readiness samples exceeded 8.5 GiB: range **10.627–10.748 GiB**, over **30.047 seconds**, with sample gaps of 0.500–0.516 seconds. The recorded pre-spawn age is **0.125 seconds**, below 15 seconds. Exit was 0, the child was reaped, and no timeout occurred: **1,483.375 seconds** against 3,660 allowed. The exact sibling inventory contains the output directory and four external files; no attempt-2 or orphan window records are present.

4. **No detected retention, identity or arithmetic fault.**  
   All 1,016 event hashes match their raw files. All 1,036 manifest-listed files match their digests and the directory inventory. The captured manifest digest matches the external exit record. Receipt sources, archived scientific sources and all five model assets—including weights and tokenizer files—match their recorded hashes. All decoded tensor values are finite. The maximum normalization residual is **9.59×10⁻¹³ nats**, below 10⁻⁹.

5. **Hook evidence supports the declared intervention.**  
   Hook counts agree throughout. Every injected target row changes; the stored after-state equals BF16 before-state-plus-reconstructed-delta at every element, with **zero addition mismatches**. Shams change nothing. Across 421 sham/injection calls, including the injected repeat, stored before-states also exactly match the corresponding clean captures. Reconstructed scales match: **18.4097182291** and **27.9202946929**. Saved FP64 vectors differ from my independently accumulated reconstruction by at most **3.06×10⁻¹⁶**; all resulting BF16 intervention arithmetic matches exactly.

6. **No detected prompt leakage or target-text contamination.**  
   All 1,016 encoded inputs decode to their expected messages and prefixes, totalling **143,367 tokens**. I checked all 3,110 sentence spans, including repeats: they match sentence-text overlap and exclude numbering labels. Injected prompts are identical across targets within every set. Evaluator metadata is absent from rendered input. This does not prove absence of pretraining exposure or every possible surface shortcut.

7. **Timing and resource records are internally consistent.**  
   Event durations sum to **1,441.287 seconds**, with mean **1.418589567 seconds**, exactly matching the recorded mean. Scoring time, **1,461.547 seconds**, lies between that sum and the external lifetime. Recorded extrema remain within guards: system free minimum **6.631 GiB**, working-set maximum **3.711 GiB**, private-memory maximum **4.465 GiB**.

**Interpretation criticism**

The seven gate-1 failures are:

| Item | Correct answer | Correct-answer margins, orders 0 / 1, nats | Interpretation |
|---|---|---:|---|
| g1-ref-01: Max’s badge | blue | −1.994 / +0.500 | Order-sensitive failure |
| g1-ref-07: Zoe’s hat | green | −2.124 / −2.748 | Wrong in both orders |
| g1-ref-11: Rose’s scarf | black | +1.756 / −3.121 | Order-sensitive failure |
| g1-ref-12: Jane’s ring | gold | +1.495 / −1.871 | Order-sensitive failure |
| g1-syn-00: boy kissed girl | boy | −0.485 / −0.617 | Wrong in both orders |
| g1-syn-05: patient helped doctor | patient | −1.902 / +1.337 | Order-sensitive failure |
| g1-lex-15: clock spring | metal | −2.140 / +0.361 | Order-sensitive failure |

Five failures reverse with option order; two remain wrong. Calling all seven “genuine comprehension errors” would overstate what an answer readout establishes. Calling them merely position bias would also be wrong: the primary score cancels a pure additive offered-position preference, which would yield zero rather than these negative averaged margins. Content preferences and content-dependent order interactions remain unresolved.

The referent result suggests positional vulnerability—7/8 first-referent versus 5/8 second-referent—but this small templated census does not isolate its cause. Syntax and lexical performance meet their subfamily thresholds. The defensible finding is failure of the specified comprehension-verification channel, with substantial order sensitivity.

Gate 2’s pattern is more specific than “random reporting.” Rotation averaging produces **cannot tell in every history**, so the collapse follows answer meaning rather than one fixed letter. Its 24/24 cannot-tell score demonstrates no uncertainty discrimination: the same answer appears in all 48 determinate histories. This is a **failed qualification instrument for later introspection inference**, and a valid behavioural failure of this model–prompt–readout combination. It is not evidence that the model lacks introspection or cannot compare explicit meanings under any wording.

I also reproduce the later descriptive changed-versus-same AUROC: **0.515625**, from 24 changed and 24 same histories, against chance 0.5. The result narrative’s assertion that there is “no hidden signal” is stronger than this post-hoc statistic supports without family-aware uncertainty and a specified equivalence bound.

Gate 3 demonstrates substantial localization at outputs after blocks 1 and 3. It does not show that those blocks contain an introspective mechanism. Later computation could detect abnormal representations or their downstream consequences.

The final-position weakness matters: position 5 scores **2/20, 1/20, 8/20 and 0/20**, versus a uniform-guess comparison of 4/20. Clean calls never uniquely choose 5. At α=4, target 1 is answered as sentence 2 in **9/20** L0 cases and **17/20** L2 cases. This is consistent with a boundary or downstream-disruption mechanism; it does not prove one. Stronger injection also reduces overall accuracy at both layers.

The crossed controls preserve the marker answer in **79/80 calls**, with the injected sentence selected once. Thus these perturbations preserve a simple visible-marker retrieval task. They do not establish preserved sentence comprehension, concept-specific access or freedom from anomaly-based localization.

Claims that would overreach include general comprehension incapacity, a demonstrated model-size cause or remedy, validated uncertainty reporting, absence of introspective access, concept identification from the injected vector, reproduction of the published assays, or transfer of this anchor to reports about natural revision.

**Limitations to record**

- Python was unavailable: the pinned executable failed because its base interpreter was missing. I did not rerun neural inference, PyTorch controls or the project adjudicator. Reconstruction used JavaScript and independent statistical calculations.
- Full hidden states outside edited spans are not retained. “No outside position changed” is supported by traces and the inspected clone-and-index hook code; it cannot be independently reconstructed from complete outside-state captures.
- Only resource extrema are retained, not the full 0.2-second telemetry. I could check their bindings, consistency and guard implementation, but not independently reconstruct the historical memory series. The actual orchestrator hold likewise lacks independently inspected bridge evidence here.
- During review, repository HEAD advanced from `44e83a0` to `679e06a`, adding the result record and proposal. All bound scientific source/input bytes still match the run receipts. I made no changes.
- Eighty raw files contain extraction captures rather than logits; the other 936 contain logits, including repeats. This matches the protocol, but descriptions of all 1,016 as “logit files” should be corrected.
- These are exposed, screen-only development materials with shared templates. Their exact census counts and clustered gate-3 intervals do not establish future-trial error rates or generalization across ambiguity families.

## Investigator answers

All findings are accepted. None changes a count or the decision.

- **Raw-file description.** The record now says that 936 of the 1,016 files hold logits and 80 hold extraction captures.
- **"No hidden signal" was too strong.** The record and plan now say the post-hoc AUC of 0.516 gives no indication of separation but, with no equivalence bound, cannot exclude a small effect.
- **Gate-1 failures.** "Order bias outweighs meaning" is withdrawn. Five failures are order-sensitive and two are wrong in both orders. Because order-averaging cancels a purely additive position preference, the failures reflect content preferences or content-order interactions that the census does not isolate.
- **Gate 2 scope.** The record now states that this is a valid behavioural failure of this model, prompt and readout, not evidence of incapacity under any wording or of absent introspection.
- **Gate 3.** The record already limited the anchor to noticing an early-layer perturbation. The reviewer's exact permutation tails and the position-5 and target-1 patterns are noted. No mechanism is claimed.
- **Limitations.** The review limitations (no Python rerun, no outside-span hidden states, resource extrema only) are recorded in the result README.
