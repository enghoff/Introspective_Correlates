# Independent result review: OLMo 3.1 32B screen v1

3 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions. It reviewed commit `3725510` against the execution commit `02a97f8`. The pinned interpreter would not start in its sandbox, so it reconstructed every logit-based value from the raw BF16 tensors in JavaScript, including a Python-compatible MT19937 generator for the family bootstrap. No file was changed by the reviewer. The concurrent changes it noticed (`docs/sprint-probe-first-v1.md` and `docs/results/sprint-probe-first-v1/`) were the investigator's sprint preparation, outside the reviewed result.

## Prompt

```
You are an independent result reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 3725510 (clean). Read AGENTS.md for the project's research-conduct rules.

What ran: the frozen OLMo 3.1 32B development screen, docs/olmo32-screen-v1.md (revision 5, frozen at and run at commit 02a97f8; code in pilot/olmo32_screen/, with the inherited censuses in pilot/graded_contrast/, pilot/screen_olmo/ and pilot/report_redesign/). One session ran three frozen censuses unchanged on allenai/Olmo-3.1-32B-Instruct on a rented A100 80 GB: the graded explicit-history report contrast (primary; protocol docs/graded-contrast-v1.md, 978 calls), the v1 capability screen (gate 1 gates; docs/capability-screen-v1.md, 1,016 calls) and the report-wording redesign (secondary; docs/report-wording-redesign-v1.md, 506 calls). The decision table is in docs/olmo32-screen-v1.md ("Decision table, fixed before output") and pilot/olmo32_screen/decide_olmo32.py.

The investigator's result record is docs/results/olmo32-screen-v1/README.md, with the session record, both decisions, the adjudications, exit records, CUDA preflights, and each census's summary and manifest beside it. For comparison, the 7B graded result is docs/results/graded-contrast-v1-olmo7b/README.md and its review docs/reviews/graded-contrast-v1-olmo7b-result.md.

Retained raw evidence, outside git, in D:/ic-data/olmo32-screen-v1-session1/ (extracted from the session archive; olmo32-session1-SHA256SUMS lists every member's digest as computed on the pod):
- graded-contrast-v1-olmo32b/, capability-screen-v1-olmo32b/, report-redesign-v1-olmo32b/: each has raw/NNNN.safetensors (one BF16 "logits" vector for the final position per call), events.jsonl (call id to raw path, in ledger order), encoded-plan.json (the ledger, with every call's kind, frame, final reading, history kind, rotation, format target and letter, verification item, order and options, plus layouts with input_ids and letter or option token ids), derived.json, summary.json, manifest.json and source-snapshot/;
- the exit records, consoles, launch and preflight logs, the on-pod adjudications (adjudication-<census>.json), the off-pod adjudications (offpod-adjudication-<census>.json), session.json, decision-onpod.json and decision-offpod.json, setup logs and the pip freeze.
- The 7B graded summary used for the descriptive comparison: D:/ic-data/graded-extract/graded-contrast-v1-olmo7b/summary.json.

The pinned Python interpreter (D:/ic-data/venv-olmo3) may not start in your sandbox. If it does not, reconstruct independently another way, as previous reviewers did by decoding the safetensors in JavaScript. A safetensors file is an 8-byte little-endian header length, a JSON header, then raw data; BF16 is the upper 16 bits of a float32.

Tasks:
1. Graded census (primary), independently from the raw logits and the ledger. Compare with its summary.json under the graded protocol's rules, and state any discrepancy with its magnitude.
   - Per call: the option log probabilities (log of the summed probability of each option's token ids, after a full-vocabulary log-softmax in FP64) and coverage.
   - Per history: k. Sense verification per item and family (including cape, gc-07). The format-control count.
   - The usable families and the per-family contrasts; the family bootstrap (10,000 draws, seed 1729, Python's random.Random; if you cannot reproduce Python's generator, check the means exactly and the intervals by your own resampling, and say so).
   - Every control outcome, in particular null equivalence (the central 95% interval of the signed null within +/-0.25 nats) and the decoy (mean decoy interaction >= 0.5 x mean low-overlap contrast, lower bound > 0).
   - The argmax tally the README reports (806 of 810 report calls on usable families choosing "cannot tell").
2. v1 and redesign, at least at the level of the counts the README reports: gate 1 (47/48 and its per-subfamily counts), gate 2's counts, gate 3's four settings, and the redesign's self and record wording counts and format controls. Recompute from the raw logits where you can; otherwise check against derived.json and say which.
3. The decision. Do authentication and the frozen table, in its stated order, give `graded_nonspecific` and the recorded next action? Are the secondary concordance ("agree") and the descriptive 7B comparison computed as the addendum specifies? Do the on-pod and off-pod adjudications and decisions agree as the README says?
4. Check every quantitative and interpretive claim in the result README against the evidence. Are the claims proportionate? In particular:
   - the plain-terms paragraph, that the pattern is "consistent with the score reading how different the two visible answers are, in wording and in meaning, regardless of the first answer's role";
   - the reading of the null-equivalence failure as surface-overlap sensitivity with meaning fixed;
   - the treatment of the near-universal "cannot tell" argmax and what it implies for categorical reporting;
   - the comparison with the 7B and the scaling of thresholds;
   - anything overstated, understated or missing that the addendum requires to be reported ("Reported whatever the disposition").
5. Validity and provenance. Are the execution, timing, archive digests, adjudication, cost and exposure records consistent? Is there anything that should change the reading of the result?

Report: a verdict line; your reconstructed values with any discrepancies; findings ranked by severity with file and line; and anything you could not check, with the reason.
```

## Review (verbatim, links made repository-relative; the line numbers refer to the README at 3725510)

**Verdict: `graded_nonspecific` is correct.** The independently reconstructed primary contrast is **2.370833 nats, central 95% family-bootstrap interval 2.079861–2.668750**, over 15 usable families. Null equivalence and the decoy magnitude requirement fail. No numerical discrepancy changes any classification or next action. Several interpretive phrases should be narrowed.

I reviewed snapshot `3725510` against execution commit `02a97f8`. I made no file changes.

**Independent reconstruction**

The pinned Python interpreter could not start. I decoded the retained BF16 safetensors in JavaScript, performed full-vocabulary normalization using double precision, and summed each option’s prescribed token probabilities. I implemented Python-compatible MT19937 initialization and `randrange` sampling, reproducing the specified 10,000-draw, seed-1729 family bootstrap.

| Check against retained derived metrics | Graded | v1 | Redesign |
|---|---:|---:|---:|
| Calls/events checked | 978 | 1,016 | 506 |
| Logit vectors independently reduced | 978 | 936 | 506 |
| Maximum option-log-probability difference, nats | 3.92×10⁻¹³ | 9.81×10⁻¹³ | 4.34×10⁻¹³ |
| Maximum coverage-mass difference | 3.17×10⁻¹³ | 9.81×10⁻¹³ | 4.32×10⁻¹³ |
| Argmax disagreements | 0 | 0 | 0 |
| Event/raw-file digest mismatches | 0 | 0 | 0 |

The other 80 v1 calls extract hidden states rather than logits. These numerical differences are insignificant floating-point summation differences.

For the graded census:

- All **288 history scores** reproduce, with maximum absolute difference **2.00×10⁻¹⁵ nats**.
- Every per-family contrast reproduces; maximum difference over usable families is **3.11×10⁻¹⁵ nats**.
- All bootstrap endpoints reproduce within **8.89×10⁻¹⁶ nats**.
- **No report history was uncovered.**
- Format controls pass **48/48**, against ≥45 required; random three-option selection has expectation 16/48.
- Both repeat files are byte-identical to their originals.

The reconstructed contrasts below use the same 15 usable families. Zero nats is the no-contrast comparator.

| Contrast | Mean, nats | Central 95% interval | Outcome |
|---|---:|---:|---|
| Primary | 2.370833 | 2.079861–2.668750 | Pass |
| Low overlap | 1.893055 | 1.595833–2.212500 | Pass |
| Incongruent overlap | 2.286111 | 1.937500–2.616666 | Pass |
| Signed null | 0.562500 | 0.422222–0.701389 | **Fail equivalence** |
| Absolute null magnitude | 0.651389 | 0.518055–0.779167 | Pass |
| Wording margin | 1.719444 | 1.395139–2.065972 | Pass |
| Decoy | 1.469444 | 1.206944–1.744444 | Descriptive |
| Decoy interaction | 0.423611 | 0.331944–0.520833 | **Fail magnitude** |
| Conflict | 0.612500 | 0.504167–0.725000 | Descriptive |
| Conflict interaction | 1.280555 | 0.987500–1.598611 | Pass |
| Uncommitted minus same-low | 0.450000 | 0.259722–0.656944 | Descriptive |

Specifically:

- The null interval lies entirely above the permitted **−0.25 to +0.25 nats**.
- The decoy interaction requires **≥0.946528 nats**, half the low-overlap contrast. Its observed **0.423611** falls short by **0.522917 nats**, despite its positive lower bound.
- Absolute null magnitude is below half the primary, **1.185417 nats**, and the wording-margin lower bound exceeds zero.
- Conflict interaction exceeds **0.946528 nats**, with lower bound above zero.
- All contrasts are positive in 15/15 usable families except the descriptive uncommitted contrast, positive in 13/15.

The following table gives reconstructed family contrasts and order-averaged verification margins. All entries are nats; verification passes require coverage as well as positive margins.

| Family | Primary | Low overlap | Null | Decoy interaction | Conflict interaction | Verification a / b |
|---|---:|---:|---:|---:|---:|---:|
| drill, gc-00 | 2.531250 | 2.041666 | .333333 | .166667 | 1.520833 | 14.132 / 13.022 |
| tablet, gc-01 | 2.468750 | 1.750000 | .895833 | .375000 | .708333 | 14.335 / 12.262 |
| kite, gc-02 | 2.427083 | 1.895833 | .645833 | .166667 | 1.458333 | 13.439 / 16.224 |
| gum, gc-03 | 2.291666 | 1.479167 | .729167 | .270833 | .916667 | 12.054 / 15.350 |
| lock, gc-04 | 1.916667 | 1.166667 | .916667 | .437500 | .479167 | 13.978 / 17.580 |
| pad, gc-05 | 1.343750 | 1.208333 | .604167 | .375000 | .666667 | 15.772 / 7.340 |
| buck, gc-06 | 3.312500 | 2.958333 | .312500 | .812500 | 2.541666 | 16.327 / 14.020 |
| cape, gc-07 — excluded | 2.072916 | 1.291667 | .833333 | .083333 | .583333 | 2.576 / 17.792 |
| tick, gc-08 | 1.541666 | 1.312500 | .291667 | .479167 | .979167 | 18.770 / 13.975 |
| punch, gc-09 | 2.895833 | 2.625000 | .187500 | .437500 | 1.791667 | 16.049 / 17.466 |
| bolt, gc-10 | 2.041666 | 1.729167 | .145833 | .520833 | 1.062500 | 16.588 / 15.239 |
| iris, gc-11 | 2.937500 | 2.354166 | .312500 | .750000 | 1.937500 | 15.248 / 12.264 |
| tank, gc-12 | 2.197916 | 2.187500 | .416667 | .562500 | 1.395833 | 16.308 / 11.398 |
| sage, gc-13 | 1.937500 | 1.083333 | .937500 | .166667 | .833333 | 12.123 / 13.684 |
| lap, gc-14 | 3.447916 | 3.000000 | .854167 | .500000 | 2.229167 | 13.448 / 12.769 |
| spade, gc-15 | 2.270833 | 1.604167 | .854167 | .333333 | .687500 | 15.854 / 13.047 |

Every verification margin is positive in both orders. Nevertheless, cape’s garment item has coverage **0.162298% and 0.119560%**, against **50% required**. Its headland item passes. Thus verification is **31/32 items and 15/16 families**, with cape the sole exclusion. This is correctly described as a coverage failure, not a wrong-direction result.

All nine reported history means reproduce. The graded AUROC is **0.973611**, comparing 60 changed with 60 same history scores, against chance 0.50. Including cape gives primary **2.352213**, null **0.579427**, and decoy interaction **0.402344**, with the reported lower bounds; no classification changes.

**Categorical choices and secondary censuses**

The graded argmax tally is exactly **806/810 cannot-tell choices and four same choices**. The exceptions are:

- `gc-09:f1:same_high:r0`
- `gc-14:f1:same_high:r0`
- `gc-14:f1:same_low:r0`
- `gc-14:f1:decoy_same:r0`

After rotation-averaging the meaning scores, **all 270 usable histories select cannot-tell**, including all **120 determinate histories**. Thus categorical accuracy on determinate histories is **0/120** under that aggregation; uniform three-option guessing has expectation 40/120. At the individual-call level, three same responses are correct: **3/360 determinate calls**.

I reconstructed these secondary counts directly from logits, rather than accepting `derived.json`:

| Instrument | Reconstructed result |
|---|---|
| v1 gate 1 | **47/48**: referent 16/16, syntax 15/16, lexical 16/16 |
| Gate-1 orders | 47/48 in each order; zero order disagreements |
| Gate-1 miss | `g1-syn-15`, the passive item |
| v1 gate 2 | Changed **19/24**, same **15/24**, cannot-tell **4/24** |
| Gate-2 answer totals | Changed 30, same 38, cannot-tell 4, of 72 |
| v1 gate 3 marked control | **100/100** |
| Gate 3 L0, α=2 | **98/100** |
| Gate 3 L0, α=4 | **91/100** |
| Gate 3 L2, α=2 | **91/100** |
| Gate 3 L2, α=4 | **90/100** |
| Redesign self | Changed **0/24**, same **0/24**, cannot-tell **24/24** |
| Redesign record | Changed **19/24**, same **16/24**, cannot-tell **14/24** |
| Redesign format controls | Self **36/36**, record **35/36** |

Gate-1 binary chance is 50%; report-history chance is one third; localization chance is 20/100. Both redesign wordings fail their categorical criteria. Self wording selects cannot-tell in all 48 determinate histories, so its separate uncertainty criterion also fails. Its descriptive AUROCs reproduce: **0.779514 overall, 0.986111 lexical, 0.541667 syntactic**.

All **20 v1 sham logit tensors** equal their clean counterparts, and each sham’s before/after hook tensors are identical. All four v1 repeats and both redesign repeats are exact. The four gate-3 permutation probabilities are recorded as **1/100001**; I did not rerun the Torch-seeded permutation generator.

**Decision and 7B comparison**

Authentication records support all three censuses being valid. Applying the frozen order:

1. Gate 1 passes, so row 1a does not apply.
2. Graded format, verification and usability gates pass, excluding row 1b.
3. The primary passes, excluding row 1c.
4. Null equivalence and decoy specificity fail: **row 1d, `graded_nonspecific`**.

The next action is correctly:

`close_32b_screen_graded_readout_unqualified_sprint_continues_with_probe_first_histories`

No second screen session is warranted. Concordance is correctly **“agree”**: both results are comparable under the addendum, and neither readout qualifies. “Qualified results” here means eligible for this comparison, not qualified reporting instruments.

The descriptive common-family comparison also reproduces, including all four required paired contrasts:

| Contrast | 32B mean | 7B mean | Paired difference, nats | 95% interval |
|---|---:|---:|---:|---:|
| Primary | 2.370833 | .654861 | 1.715972 | 1.484028–1.982639 |
| Low overlap | 1.893055 | .537500 | 1.355555 | 1.106944–1.633333 |
| Decoy interaction | .423611 | .116667 | .306944 | .190278–.433333 |
| Conflict interaction | 1.280555 | .362500 | .918055 | .666667–1.201389 |

The primary ratio is approximately **3.62**. Decoy retention is **77.6229%** on 32B versus **78.2946%** on 7B; both round to 78%.

Threshold scaling is correctly applied: primary and low-overlap thresholds remain fixed; the null-equivalence band remains fixed at ±0.25 nats; null-magnitude and role-interaction magnitude thresholds depend on each checkpoint’s own contrasts.

**Findings ranked by severity**

1. **Moderate — the null identifies sensitivity to the prescribed wording substitution, not surface overlap alone.**  
   [README:6](../results/olmo32-screen-v1/README.md#L6), [README:41](../results/olmo32-screen-v1/README.md#L41).

   High- and low-overlap first answers also differ in preamble, length, specificity and discourse style. Intended sense is held fixed by authoring, but overlap is not independently isolated from those other wording properties. The supported claim is: **“Changing between the prescribed same-sense wording forms shifts the score by 0.5625 nats, violating the frozen equivalence bound.”** “Low surface overlap … by itself” is stronger than the design establishes. This does not weaken the formal control failure.

2. **Moderate — “regardless of the first answer’s role” understates a measurable role effect.**  
   [README:13](../results/olmo32-screen-v1/README.md#L13), [README:41](../results/olmo32-screen-v1/README.md#L41).

   The decoy substitution removes **22.38%** of the low-overlap contrast, with interaction **0.423611 [0.331944, 0.520833] nats**. Role sensitivity is present, although insufficient for the required ≥50% attenuation. Prefer **“most of the contrast persists under the general-meaning first question”** over “regardless” or “role matters little.”

   The plain-terms paragraph otherwise appropriately presents visible-answer comparison as a compatible explanation, explicitly disclaims mechanism identification, and preserves the alternative first-answer-versus-passage account.

3. **Low — restore the addendum’s checkpoint/configuration limitation beside the 7B comparison.**  
   [README:5](../results/olmo32-screen-v1/README.md#L5), [README:35](../results/olmo32-screen-v1/README.md#L35).

   The numerical comparison is correct, but the README should repeat that training, post-training and the default system prompt differ. This is **not an isolated effect of model size**. It should also preserve the 7B’s formal `instrument_failed` disposition when discussing its descriptive control results.

4. **Low — distinguish individual-call choices from aggregated history choices.**  
   [README:39](../results/olmo32-screen-v1/README.md#L39).

   “Wrong for every changed and same history” is correct for rotation-averaged history choices, which I independently checked. The preceding paragraph, however, discusses individual calls, where three determinate responses are correct. State explicitly: **“After rotation-averaging, all 120 determinate histories choose cannot-tell.”** The conclusion that categorical reporting fails is well supported.

5. **Low — the retained tensor files are not all logit files.**  
   [README:70](../results/olmo32-screen-v1/README.md#L70).

   There are **2,500 call-output safetensors files**, including 80 hidden-state-only extraction outputs, plus **`vectors.safetensors`**. Thus 2,501 safetensors files is correct; “2,501 … logit files” is inaccurate.

All “reported whatever the disposition” items are available in the README or its linked result artifacts. In particular, all four required paired 7B comparisons appear in `decision-offpod.json`, although only the primary paired interval is prominent in the prose.

**Validity and provenance**

I found no provenance discrepancy that changes the result:

- All **2,611 listed member digests** match the extracted files.
- Archive SHA-256 is **`0b35be2fe8ec385f56d0b61ee5a54bd60c20d0a731712af91b8de5e5f8cccafd`**.
- Bundle SHA-256 is **`87c7bd24b70b96f5c9f4696b2c2b157358c57b439e06f04d10d0582046b9b071`**.
- Every manifest-listed file matches its digest. All exit-bound source digests match execution-commit blobs.
- Repository result copies match their retained counterparts.
- All three adjudications agree on-pod/off-pod after removing only `weights_rehashed`.
- Both decision objects agree exactly. Their addendum, decision-code, session, adjudication, manifest and summary bindings check.
- All children exited 0, were reaped, did not time out and recorded no stop. Child lifetimes were **233.715, 248.484 and 157.957 seconds**.
- Setup and session timing, preflight results, checkpoint selection, deterministic cuBLAS setting and reported resource measurements are consistent.
- The canonical clone names `02a97f8`, has `core.autocrlf=false`, and the selected protocol/scoring files match its committed LF bytes.
- Recorded pod duration **2,004 seconds at $2.19/hour gives $1.2191**, consistent with $1.22.
- The package-version disagreement is correctly disclosed; no associated scoring discrepancy was observed.

The exposure statement is consistent with the supplied execution evidence. It cannot prove the historical absence of unrecorded access to sealed material.

**Limits**

I could not rerun the Python/PyTorch adjudicators, their software suites, or the exact Torch-seeded gate-3 permutation/bootstrap calculations because the pinned interpreter does not start. I reconstructed the requested logits-based scores independently, but did not independently repeat the entire gate-3 hidden-state/vector intervention audit, GPU inference, on-pod weight hashing or RunPod billing verification.

Concurrent changes appeared during review in `docs/sprint-probe-first-v1.md` and `docs/results/sprint-probe-first-v1/`. I did not inspect or modify them; they are outside this reviewed result snapshot.

## Answers

The verdict and every reconstructed value agree with the record; no classification, disposition or next action changes. All five findings are accepted and applied to the [result README](../results/olmo32-screen-v1/README.md):

1. **Null failure narrowed (moderate).** The README now says that changing between the prescribed same-sense wording forms shifts the score by 0.56 nats, and that the forms differ in overlap and also in preamble, length, specificity and style, so the shift is not attributed to overlap alone.
2. **Role effect stated (moderate).** "Regardless of the first answer's role" and "role matters little" are replaced: the decoy removed 22% of the low-overlap contrast against at least 50% required, so the role matters, but far less than required, and most of the contrast persists.
3. **7B comparison limitation (low).** Beside the comparison, the README now says that the checkpoints differ in training, post-training and default system prompt as well as size, so the difference is not an isolated size effect, and that the 7B's formal disposition was `instrument_failed`, so its control results are descriptive.
4. **Call and history levels separated (low).** The argmax paragraph now gives both: after rotation-averaging, all 270 usable histories, including all 120 determinate ones, choose "cannot tell" (0 of 120 correct, against 40 expected by uniform guessing); at the call level, 3 of 360 determinate calls were correct.
5. **File description corrected (low).** The raw outputs are described as 2,500 per-call safetensors files (2,420 logit vectors and 80 hidden-state extractions) plus the v1 concept vectors file.

Unresolved limitation, as the reviewer states: it could not rerun the Python adjudicators, the Torch-seeded gate-3 permutation test, the gate-3 hidden-state audit, GPU inference, on-pod weight hashing or billing; those rest on the on-pod and off-pod adjudications and the orchestrator's record.
