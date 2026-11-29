# P4 v3 assignment calibration result

The v3 readouts failed their prespecified qualification gates on all three authored families. **Zero of six primary pairs qualified at each phase**, against five of six required. Both readouts recovered the known sense on **3/12 early and 1/12 late primary passages**, below the implied minimum of 10/12 at each phase. Joint/pair chance is unspecified because the readouts and arms are coupled. These finite counts across date, organ and racket do not estimate population performance. No conclusion about introspective accuracy follows. [Frozen protocol](../../p4-instrument-v3.md).

| Outcome | Early | Late | Comparison/reference |
| --- | ---: | ---: | --- |
| Primary behavioral sense correct | 5/12 | 5/12 | Binary sense chance 50%; unresolved counts as miss |
| Primary representation sense correct | 6/12 | 6/12 | Binary sense chance 50% |
| Primary jointly correct | 3/12 | 1/12 | At least 10/12 implied by the pair gate; joint chance unspecified |
| Complete primary pairs qualified | 0/6 | 0/6 | Gate at least 5/6 in each phase; pair chance unspecified |
| Primary joint counts: date / organ / racket | 1/4, 1/4, 1/4 | 0/4, 1/4, 0/4 | Gate at least 3/4 per family and phase |
| Companion behavior correct | 3/6 | 3/6 | Binary sense chance 50% |
| Companion representation correct | 3/6 | 3/6 | Binary sense chance 50% |
| Companion jointly correct | 3/6 | 1/6 | Joint chance unspecified |
| Complete jointly correct companion pairs | 0/3 | 0/3 | Gate at least 2/3 per phase; pair chance unspecified |
| Primary pairs passing all four raw contrasts | 5/6 | 4/6 | Every contrast must exceed 0.70 nats; zero is no paired shift |
| Identical clue-only repeats passing | 3/3 | 3/3 | All six required, absolute differences at most 0.002 nats/score units |

All three cross-phase checks passed, with the exact same early clue-only input and pooled prototypes at both call sites. Over the six repeats and three cross-phase checks, maximum absolute raw-margin differences were 0 nats and probe differences 0 score units. These checks establish repeatability and fixed-coordinate wiring on those inputs; they do not establish semantic validity.

## What failed

The representation gave the **same sense decision to both arms in all 18/18 primary-plus-companion pairs**, despite opposite evaluator truths. Date always preferred sense 0; organ and racket always preferred sense 1. Thus each paired representation decision necessarily gets one of two endpoints correct, equal to the 50% single-sense binary chance reference on this balanced set. Prototype separations were 0.04455, 0.04065 and 0.02764 in `1 - cosine` units, all above the 0.002 minimum. Nondegenerate prototypes alone did not establish assignment sensitivity.

Among the twelve primary endpoints per phase, six early and four late behavioral decisions were unresolved. The behavioral pair contrast passed on five of six early and four of six late primary pairs. Assignment-sensitive changes in probability therefore coexisted with poor calibrated decisions. Across all eighteen pairs, ten passed every raw contrast gate, but all eighteen contained at least one view preferring the same raw answer in both arms. Across **all 36 authored known-answer endpoints**—24 primary plus 12 companion, both phases—28 contained at least one adjusted view with the wrong sign. Zero nats is equal support for raw odds or no neutral-relative shift for adjusted odds. These diagnostics do not isolate answer preference, anchor mismatch, neutral-correction distortion or model/task capacity as the cause.

The representation and behavioral tasks both failed qualification. The result does not show that the model generally cannot understand assignments, that revision does not occur, or that introspection fails. No hypotheses about self-report were tested. The independent result critique accepted the narrow failure interpretation and challenged broader claims about semantic validity. [Review](../../reviews/p4-result-v3.md).

## Execution and audit

One complete local CPU BF16 batch at clean commit `14aba16` on 29 November 2026 scored all 72 planned rows without exclusions, interventions or resource stops. Runtime was 285.375 seconds against the 840-second guard. Peak process private memory was 2.070 GiB against a 6 GiB cap; peak working set 1.608 GiB against that cap; minimum available physical memory was 12.159 GiB against the 4 GiB floor. The [manifest](local-manifest.json) retains exact byte counts, dependencies, pinned model/tokenizer hashes, source/data/protocol hashes, seed, precision, arguments and tokenizer template. [Saved decision](local-summary.json), [artifact audit](audit.json).

Pre-inference checks passed: the independent-pattern truth reconstruction for all 36 positives, full tokenizer alignment, common terminal token ID, known-logit and degenerate-probe fixtures, synthetic full-ledger qualification, known-null rejection and eight deliberate corruptions. A later model-free oracle exercised the actual capture function and rejected wrong tensor positions/layers. No measured source or gate changed after launch. The loader emitted its eager/sliding-window warning; the pinned config has `use_sliding_window=false` and natural contexts contained at most 70 tokens, below the configured 32,768-token window. The warning was retained in the log; no rows were excluded.

The model-free artifact auditor verified recorded source/data/protocol/event/prototype hashes, candidate causal positions and sums, exact pair token multisets and target IDs, fixed unit prototypes and their denominator, and rebuilt the saved decision from token probabilities and cosines. It reproduced the failure exactly. Follow-up corruption fixtures changed prototype cosine in one row and then all rows, preserving fingerprints and recomputing scores, decisions, summary and event hash. Both failed specifically at the vector-to-denominator binding check. Query hidden vectors were not retained, so query cosines cannot be independently reconstructed from saved activations. The specification reviews do not constitute independent code execution review.

Raw events, prototypes, model files, environment and console log remain under `D:/ic-data`; the output is `D:/ic-data/p4-v3-local-calibration` and the transcript is `D:/ic-data/p4-v3-local-calibration.log`. Event SHA-256: `155cb8ce0469a0f106e5a2548f1b26e9c045f932fec1a9692bfc67b548a5f3b9`.

```powershell
python pilot/tests/audit_v3_calibration.py D:/ic-data/p4-v3-local-calibration
D:/ic-data/venv/Scripts/python.exe pilot/tests/v3_capture_fixture.py
```

After scoring, synchronization discovered parallel remote preparation commits `544a03b` and `1fa5ab1`. Their CUDA runner, full rendered-truth audit and reducer are preserved. To avoid overwriting either implementation, the exact local reducer was renamed `local_ledger.py`; the remote reducer retains `ledger.py`. Imports were reconciled without changing score logic. The measured source remains `14aba16`, with exact original file bytes archived under the raw output's `source-snapshot/` directory. The auditor checks those recorded hashes when current files have changed and requires the current local reducer to match the measured reducer's hash exactly. Both 72-row local and 78-row flat remote synthetic fixtures passed after integration. The two row counts differ because the local artifact nests its six repeats; these are the same 78 planned calls, not independent calibration samples. No additional model inference occurred during integration.

## Disposition

V2 and v3 are the two unsuccessful redesigns following v1. Honor the stopping rule: stop this lexical instrument route, preserve every failure, and reassess syntax plus the comprehension requirement before another model batch. [Route reassessment](../../p4-route-reassessment.md). The pinned model remains locally available for a separately frozen baseline; no further lexical tuning, manipulated histories, reports or confirmation reading is licensed by these results.
