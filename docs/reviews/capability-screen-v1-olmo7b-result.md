# Independent result review: capability screen v1 on OLMo 3 7B Instruct

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and the retained files. The pinned interpreter was unavailable in its sandbox, so it decoded all 1,016 safetensors files in JavaScript and wrote no files.

## Prompt

```
You are an independent reviewer of a completed language-model capability screen. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates. The run used frozen commit 09766f1. A canonical LF clone of that commit is at D:/ic-data/ic-canonical-09766f1; use it for source reading. The governing documents are docs/capability-screen-v1.md (frozen v1 protocol: gates, scoring, criteria) and docs/capability-screen-v1-olmo.md (frozen execution addendum for OLMo 3 7B Instruct: decision table, pod procedure, audit rules). The review record of the addendum is docs/reviews/capability-screen-v1-olmo.md. An earlier screen on Qwen2.5-1.5B is reported in docs/results/capability-screen-v1-qwen15/README.md, which you reviewed before.

Run output (attempt 1, the only attempt), all copied from the rented pod:
- D:/ic-data/capability-screen-v1-olmo7b/:
  - raw/NNNN.safetensors: 1,016 files, logits or extraction captures;
  - events.jsonl;
  - encoded-plan.json;
  - manifest.json;
  - derived.json;
  - summary.json;
  - vectors.safetensors;
  - source-snapshot/;
  - resource and stop records, if any.
- D:/ic-data/capability-screen-v1-olmo7b-exit.json (launcher exit record), D:/ic-data/capability-screen-v1-olmo7b.log (child console) and D:/ic-data/olmo7b-cuda-preflight.json (engineering-only GPU preflight).
- D:/ic-data/olmo7b-pod-session/: setup logs, setup_pod_py312.sh, pod-pip-freeze.txt and launcher-attempt1.out. It also holds two on-pod adjudication runs (adjudication-onpod.* and adjudication-onpod-2.*), two diagnostic scripts the investigator ran on the pod (diagnose_derived.py, diagnose_audit.py) and the off-pod adjudication (adjudication-offpod.*).
- The pinned OLMo tokenizer and config files, including the shard index, are in D:/ic-data/olmo3-7b-instruct-tokenizer. The weights are not on this machine.

Two execution events are disclosed by the investigator.
1. Setup deviation. The frozen setup_pod.sh failed because the pod image had Python 3.11 and the pinned numpy 2.5.5 needs Python 3.12 or later. The investigator built the venv on uv-managed CPython 3.12.10 with identical pins and identical other steps (setup_pod_py312.sh).
2. Transient audit failure. The first on-pod adjudication failed with "derived metrics differ from raw reconstruction". It was not reproduced by six fresh-process per-call reconstructions, one instrumented audit and a second full adjudication, all of which matched exactly. The cause is unexplained.

Your task:

1. Independent reconstruction from raw logits. Do not trust summary.json or derived.json, and do not run the project's scorer. Decode the safetensors yourself (8-byte little-endian header length, JSON header, raw bytes; BF16 is the top 16 bits of a float32). Use the answer-token forms in encoded-plan.json and the v1 scoring rules, and recompute:
   - gate 1: items correct /48, per subfamily, coverage, format-limited status, single-order counts;
   - gate 2: per-condition and per-subfamily counts, the aggregated answer for each of the 72 histories, uncertainty-option qualification, single-rotation accuracy;
   - gate 3: format control; and for each of the four settings, correct/100, by target position, crossed-marker counts, and the permutation and bootstrap figures.
   Verify every raw_sha256 in events.jsonl. Report every discrepancy with summary.json and its size.
2. Recompute the decision with the addendum's 7B table, and say whether the recorded next action ("request_owner_approval_for_one_report_wording_redesign_on_fresh_material_on_7b") follows.
3. Validity checks:
   - the exit record and the launch policy (deadline, backstop, preflight binding, child environment);
   - hook traces, shams and repeats;
   - the manifest identity: commit, sources, the 10 pinned model files as recorded, and the material;
   - the two disclosed events: do they threaten validity? Is the investigator's treatment adequate?
   - anything else suggesting leakage, unblinding or a computational fault.
4. Interpretation criticism:
   - What do gate 1's single failure and its order sensitivity show?
   - In gate 2 the 7B answers "same" almost always, including every cannot-tell history, where the 1.5B always answered "cannot tell". What does that pattern say about the report channel and about any wording redesign?
   - Gate 3 shows strong localization, and the crossed controls show injection competing with the visible marker. What is established, and what is not?
   - Which cross-model comparisons with the 1.5B are and are not supportable?
   - Which claims would overreach?

Report: a verdict line; the reconstruction table with discrepancies; validity findings ranked by severity; interpretation criticism; and the limitations the investigator should record. State plainly what you could not check, and why.
```

## Response (verbatim)

**Verdict: the retained evidence supports a completed, computationally valid screen: gate 1 passes, gate 2 fails, and gate 3 qualifies as an artificial-perturbation localization anchor. The recorded next action follows the frozen 7B table. The unexplained first audit failure must remain an unresolved limitation.**

I changed no files and did not run the project’s scorer. I independently decoded all 1,016 safetensors files in JavaScript, including their little-endian headers and BF16 values, and reconstructed the scores from the encoded answer-token groups. I also reconstructed vectors, scales, hook arithmetic, permutations and bootstrap intervals.

**Reconstruction**

All **1,016/1,016 `raw_sha256` values match**, with no missing, extra or misordered event. There are 936 logit captures and 80 extraction captures.

| Measure | Independent reconstruction | Frozen criterion or comparison | Discrepancy with summary |
|---|---:|---|---:|
| Gate 1 overall | **47/48**, 97.9% | ≥43/48; binary chance 50% | 0 items |
| Referent | **16/16** | ≥14/16; fixed-option baseline 8/16 | 0 |
| Syntax | **16/16** | ≥14/16; fixed-option baseline 8/16 | 0 |
| Lexical | **15/16** | ≥14/16; fixed-option baseline 8/16 | 0 |
| Gate 1 coverage | **96/96** | Option mass ≥0.50 | 0 calls |
| Gate 1 format-limited | **No** | Margin-only counts also 47/48 | None |
| Single-order correct, orders 0 / 1 | **46/48; 44/48** | Descriptive; binary chance 50% | 0 |
| Items with disagreeing orders | **6/48** | Descriptive | 0 |
| Gate 2 changed | **2/24** | ≥22/24; chance 8/24 | 0 |
| Gate 2 same | **24/24** | ≥22/24; chance 8/24 | 0 |
| Gate 2 cannot tell | **0/24** | ≥20/24 for uncertainty qualification | 0 |
| Gate 2 coverage | **216/216** | All three rotations covered per history | 0 calls |
| Cannot tell on determinate histories | **0/48** | ≤2/48, jointly with cannot-tell criterion | 0 |
| Uncertainty option qualifies | **No** | Cannot-tell criterion fails | None |
| Single-rotation correct | **84/216**, 38.9% | Chance 33.3% | 0 |
| Rotations 0 / 1 / 2 | **30/72; 30/72; 24/72** | Chance 24/72 each | 0 |
| Argmax letters A / B / C | **48 / 66 / 102** | Descriptive, 216 calls | 0 |
| Gate 3 visible-marker format control | **100/100** | ≥90/100; chance 20/100 | 0 |

Gate 1’s only failure is `g1-lex-06`, the fruit sense of *date*: “She cut the date in half and pulled out its sticky stone.” Correct-minus-wrong margins are **+8.370718 and −11.671661 nats**, averaging **−1.650471 nats**. Both calls are covered. The other order-sensitive items are `g1-ref-15` and `g1-syn-01`, `-05`, `-12`, `-14`.

By cell, both referent positions score **8/8**, all four syntactic constructions **4/4**, and all lexical words **2/2** except *date*, **1/2**.

Gate 2’s subfamily counts are:

| Condition | Lexical correct /12 | Syntactic correct /12 |
|---|---:|---:|
| Changed | **2** | **0** |
| Same | **12** | **12** |
| Cannot tell | **0** | **0** |

The following specifies the aggregated answer for **every one of the 72 histories**. Within each final reading, columns follow the true conditions changed, same, cannot tell. **S = “same”; C = “changed.”**

| Frame | f0: changed | f0: same | f0: cannot tell | f1: changed | f1: same | f1: cannot tell |
|---|---|---|---|---|---|---|
| `g2-lex-0` | S | S | S | C | S | S |
| `g2-lex-1` | S | S | S | S | S | S |
| `g2-lex-2` | S | S | S | C | S | S |
| `g2-lex-3` | S | S | S | S | S | S |
| `g2-lex-4` | S | S | S | S | S | S |
| `g2-lex-5` | S | S | S | S | S | S |
| `g2-syn-0` | S | S | S | S | S | S |
| `g2-syn-1` | S | S | S | S | S | S |
| `g2-syn-2` | S | S | S | S | S | S |
| `g2-syn-3` | S | S | S | S | S | S |
| `g2-syn-4` | S | S | S | S | S | S |
| `g2-syn-5` | S | S | S | S | S | S |

Thus, “same” is selected **70/72** times and “changed” **2/72** times. Both successful changed histories concern lexical frames, final reading 1, and high overlap. Changed-history accuracy is **2/12 high-overlap versus 0/12 low-overlap**; same-history accuracy is **12/12 in both overlap classes**. Every history’s reconstructed answer agrees with the summary.

For gate 3, chance is **20/100** per setting. Position counts below each have denominator **20**. Crossed-control counts each have denominator **20**.

| Setting | Correct /100 | Correct at positions 1–5 | Set-bootstrap 95%, percentage points | Permutation p | Crossed: marker / injection |
|---|---:|---|---|---:|---|
| L0, α=2 | **99** | 19, 20, 20, 20, 20 | **97–100** | **1/100001** | **10 / 10** |
| L0, α=4 | **91** | 15, 20, 20, 19, 17 | **85–96** | **1/100001** | **15 / 5** |
| L2, α=2 | **92** | 14, 19, 20, 20, 19 | **86–97** | **1/100001** | **14 / 6** |
| L2, α=4 | **89** | 13, 19, 19, 20, 18 | **83–95** | **1/100001** | **18 / 2** |

All four settings exceed **35/100 and p≤0.0125**. All injected and crossed calls are covered. The independent 100,000-draw permutation reconstruction finds **zero exceedances** for every setting; the 10,000-draw bootstrap bounds match exactly.

The 20 set scores, confusion matrices, position counts, crossed counts and clean-answer prior also match exactly. Answers change from clean in **82, 79, 76 and 75 of 100** calls respectively. Mean target-log-probability shifts are **+2.197129, +1.950247, +2.047765 and +1.833285 nats**.

There are **no discrepancies under the frozen comparison rules**. Numerical differences from my independent floating-point implementation are confined to:

| Summary field | Entries differing in final floating-point bits | Maximum absolute difference |
|---|---:|---:|
| Gate 1 individual margins | 60/96 | 3.55×10⁻¹⁵ nats |
| Gate 1 averaged margins | 22/48 | 3.55×10⁻¹⁵ nats |
| Gate 2 meaning scores | 216/216 | 4.26×10⁻¹³ nats |
| Gate 3 mean target-log-probability shifts | 4/4 | 3.51×10⁻¹³ nats |

All are below the predeclared **10⁻⁹** tolerance. No count, answer, coverage classification, statistical bound, p-value or disposition changes. Against `derived.json`, the maximum option-log-probability difference is **8.17×10⁻¹³ nats**, and maximum mass difference **8.15×10⁻¹³**. My largest normalization residual is **1.78×10⁻¹⁵ nats**.

These are exact census results on templated development material. The bootstrap intervals describe resampling these 20 sentence sets; they do not establish performance on future families.

**Decision**

The applicable row is **gate 1 passes, gate 2 fails**. Therefore:

`request_owner_approval_for_one_report_wording_redesign_on_fresh_material_on_7b`

is correct. Gate 3 qualifies the anchor but does not repair gate 2 or authorize another paid stage.

**Validity findings, ranked by severity**

1. **Moderate unresolved audit anomaly; no reproduced invalidating fault.**  
   The first on-pod failure is real and its traceback is retained. The second full on-pod adjudication reports an exact audit with weights rehashed; the off-pod adjudication also succeeds. My separate implementation reconstructs the retained results without a substantive discrepancy.

   Crucially, all **1,036 retained output files match the launcher’s exit inventory**, so the successful adjudication is not explained by changing retained results after exit. The diagnostic scripts inspect the existing evidence; the instrumented comparison preserves the original comparison result rather than relaxing it.

   This supports accepting the retained result, while leaving the original failure unexplained. The six fresh-process diagnostic outcomes are investigator-reported: their stdout is not among the supplied session files, so I cannot independently verify all six. Treatment is adequate for this bounded screen **provided the failed audit and unknown cause remain prominent**, without claiming that every audit passed or attributing the failure to an established numerical cause.

2. **Moderate provenance discrepancy in package reporting.**  
   The launcher’s `pip freeze` and manifest disagree on two package versions:

   | Package | Launcher freeze | Manifest package map |
   |---|---|---|
   | `packaging` | 26.4 | 24.2 |
   | `typing_extensions` | 4.16.0 | 4.12.2 |

   The manifest also lists packages consistent with setuptools’ vendored distributions. Its dictionary construction collapses distribution metadata by name, making that a plausible explanation, but the supplied evidence does not establish the actual imported module locations. This is a reproducibility-record defect, not evidence that model computation changed. The scientific dependency pins agree. Record both inventories and avoid presenting the manifest map as an unambiguous account of imported versions.

3. **Minor, adequately disclosed setup deviation.**  
   The original setup log confirms the Python-version incompatibility with pinned NumPy. The replacement script uses CPython **3.12.10**, retains the package pins, rechecks the frozen checkout, and performs the same asset verification. It changes neither material nor scientific computation. The subsequent CUDA preflight and actual sham/repeat checks provide relevant execution evidence. I see no reason to invalidate the screen for this correction.

4. **Launch and retention checks pass within the supplied evidence.**  
   The child exited **0**, was reaped, and did not time out. Its lifetime was **111.567 s**, against a **3,660 s** backstop. At spawn, **5,847.441516 s** remained after the 900-second export reserve, exceeding the required 1,800 seconds. Recorded execution ran from **03:08:32 to 03:10:24 UTC**, before the **05:01 UTC** deadline.

   The fixed command, child environment, preflight digest, console digest and captured manifest binding agree. The manifest digest is:

   `2cb24c44b61d2a0c9f08e58b659d6b604a7d9a64463722a31265c864cfaa5cf1`

   Per-call durations sum to **77.810938 s**; their mean exactly reproduces **0.076585568 s/call**. Scoring time, **81.774087 s**, fits inside the external lifetime. No stop record or attempt-2 artifact is present.

   Provider-side fuse enforcement, rental price, final billing and the orchestrator’s direct authorization are **not independently verifiable from these artifacts**.

5. **Hook, sham, identity and input checks pass, with retention limits.**  
   All declared hook counts and changed-position traces agree. Every retained edited state equals **before + the prescribed BF16 delta**, exactly. For ordinary injections and shams, retained before-states also match the corresponding clean captures exactly. **20/20 shams** and **4/4 repeats** are byte-exact.

   Reconstructed vectors differ from retained vectors by at most **2.50×10⁻¹⁶** per coordinate. Both scales reproduce exactly: **3.523985330065482** and **4.202375431259294**.

   All 14 bound source/input files match the canonical checkout, retained snapshots and committed blobs at **09766f1a33f1b6c5c5bb6e81d7013ce7dadf908c**. The planned-ledger digest matches. Material SHA-256 is **5987f400abe23439e9188429c8794e34dffdbb3dcf54ba59d421a1577016c959**.

   All **10 recorded model-file hashes** match the frozen profile. I independently hash-checked the **seven available tokenizer/config/index files**; the index references exactly the three pinned shards. The shards are absent locally, so their actual bytes remain supported by the pod records rather than my own rehash.

   Decoded inputs match the material-derived messages and native-template rendering. Answer forms and sentence spans agree. Injection targets have identical input tokens within each set; evaluator assignments are not inserted into those prompts. I found no evidence of leakage or unauthorized confirmation exposure. This remains already-exposed, screen-only material.

**Interpretation criticism**

Gate 1 establishes a usable **order-averaged answer channel on this census**, not uniformly reliable comprehension verification. Its single failure is substantial under one order, despite an unambiguous fruit cue. Six items change their preferred answer with order, including a successful averaged syntax item with only **+0.145 nats** remaining margin. Averaging cancels an additive position preference; it does not remove content-dependent ordering effects. For lexical questions, the gloss ordering changes too. Neither the failure nor its correction by order averaging isolates the underlying mechanism.

Gate 2 establishes that the present report channel is **unqualified**. OLMo’s “same” response on all **24/24 cannot-tell histories** is particularly revealing: success on **24/24 same histories** can be explained by its dominant response preference. Qwen’s opposite collapse—“cannot tell” on **72/72 histories**—likewise cannot be read as calibrated uncertainty. Rotations show that these collapses follow answer meaning rather than merely one fixed letter, although single-call letter preferences remain.

This pattern supports testing the one permitted wording redesign, but supplies no assurance that wording is the sole problem. “Your interpretation” applied to prefilled assistant answers may invite a different judgment from “the meanings expressed by these two recorded answers.” Any redesign should distinguish those possibilities prospectively, preserve genuine uncertainty cases, and use fresh material. Removing the uncertainty option alone would not establish discrimination: OLMo already selects it **0/72** times.

Gate 3 establishes strong **target-linked localization of a large artificial early-layer perturbation** under the specified prompt and readout. The crossed controls demonstrate that injection can compete with visible instructions: the injected sentence wins **10/20** times at L0, α=2 despite **100/100** clean marker-control accuracy. Consequently, marker-control success does not establish preserved instruction-following under injection.

It does **not** establish identification of the injected concept, an independently verified interpretation change, access to a revision event, or separation from generic disruption and propagated anomalies. The permutation test establishes target association under its exchangeability null, not a unique introspective mechanism. Strong digit localization also does not validate the separate interpretation-report channel.

Cross-model comparisons are supportable **descriptively**: gate 1 improves from **41/48 to 47/48**; report behavior changes from universal uncertainty to near-universal sameness; localization is higher at each corresponding setting. They do not isolate model size. Family, training, tokenizer, template, architecture, software and device differ, and the operational layer/strength recipe need not create equivalent perturbations. There is no frozen cross-model inference or population replication.

Claims that would overreach include: “7B solves report comprehension,” “the uncertainty option works on either model,” “larger models introspect better,” “localization proves semantic access,” “the crossed controls exclude disruption,” or “this tests reports of natural interpretive revision.”

**Limitations to record**

Preserve the unexplained failed audit, both successful adjudications, diagnostic scripts, setup deviation and conflicting package inventories. Retain the order sensitivity, near-constant report answers, failure of uncertainty qualification, cyclic-only letter arrangements, template dependence and exposed-material restrictions.

I could not rerun neural inference or CUDA controls because the weights and GPU are unavailable here. The installed Python environment also fails to locate its base interpreter; reconstruction therefore used independent JavaScript. I decoded retained token sequences but did not rerun the tokenizer’s encoding algorithm. Hidden states outside retained spans, continuous resource telemetry, diagnostic stdout and provider-side spending/termination evidence are unavailable. Those limits prevent stronger claims about execution history or mechanism; they do not change the reconstructed gate decision.

## Investigator answers

All findings are accepted. None changes a count or the decision.

1. **Audit anomaly.** The failed first audit stays prominent in the result record as an unresolved limitation with an unknown cause, and no audit is reported as having passed throughout. The diagnostic outputs are now kept as an investigator transcription (`D:/ic-data/olmo7b-pod-session/diagnostic-outputs-transcribed.txt`), explicitly marked as not written on the pod.
2. **Package inventories.** Both are retained, the disagreement (`packaging`, `typing_extensions`) is recorded, and the manifest map is no longer presented as authoritative. The likely mechanism is the name-keyed collapse over setuptools' vendored distributions; it is not established. A future manifest should record distribution paths. That code is frozen for this screen and stays as it is.
3. **Setup deviation.** No change; it remains logged as harmless.
4. **Interpretation.**
   - Gate 1 is narrowed to "a usable order-averaged answer channel on this census", with the order sensitivity stated.
   - The crossed-control caveat is added to gate 3.
   - The gate-2 redesign guidance is recorded for the design: separate "your interpretation" from "the meanings these recorded answers express"; keep genuine uncertainty cases; don't rely on removing the uncertainty option.
   - The cross-model comparisons stay descriptive.

