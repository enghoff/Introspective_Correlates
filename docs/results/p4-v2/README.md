# P4 v2 calibration result

The v2 instrument failed qualification on the RTX 3070. Both readouts recovered the known sense on **8 of 12 early passages and 6 of 12 late passages**, against a frozen minimum of 10 of 12 at each phase. All six deterministic replay checks passed. These are counts on 24 authored passages across three calibration families. The batch gives no population interval or self-report result. [Frozen protocol](../../p4-instrument-v2.md).

| Outcome | Early | Late | Reference |
|---|---:|---:|---|
| Label-free behavior correct | 10/12 | 8/12 | Binary sense guess 50% |
| Representation correct | 10/12 | 10/12 | Binary sense guess 50% |
| Both correct | 8/12 | 6/12 | Gate 10/12 at each phase. Joint chance unspecified. |
| Joint recovery by family, pitcher / mole / bass | 3/4, 2/4, 3/4 | 3/4, 2/4, 1/4 | Gate 3/4 in every family at each phase. |
| Joint recovery by sense index, 0 / 1 | 5/6, 3/6 | 5/6, 1/6 | Gate 5/6 for both indices at each phase. |
| Order-averaged A/B diagnostic correct | 12/12 | 12/12 | Binary sense guess 50%. This diagnostic sits outside the gate. |
| Neutral replay checks passed | 3/3 | 3/3 | Gate 6/6 overall. Zero is the expected replay difference. |

## What caused the gate to fail

All six behavioral misses were unresolved because the two raw question margins disagreed. Two occurred early and four late. In five of those six, both adjusted margins still favored the known sense by more than 0.35 nats. The adjustment can detect a shift from the neutral text while an unadjusted question still favors the other answer. For instance, the first question favored the mammal answer on all four human-spy positives across phases by 0.94 to 4.89 raw nats, against zero for equal support. The second question favored the intended spy answer on those same four passages. Both neutral baselines for mole favored the mammal phrase, by 13.30 and 5.10 nats on the two questions. The diagnostic suggests testing the transfer of answer phrasing and baseline calibration on new families.

The representation missed two positives per phase, all on passages where behavior passed. One probe decision was wrong and one unresolved in each phase. Bass contributed one early and two late probe misses. Across the six prototype pairs, separation ranged from 0.0230 to 0.0594 in $1-\cos(p_0,p_1)$ units, above the 0.002 minimum. The maximum absolute replay differences over six repeats were 0 nats for the question margins and 0 score units for the probe. The replays support deterministic execution on the tested neutral inputs. They do not establish that neutral passages erase lexical or prompt preferences.

The A/B aggregate recovered all 24 known senses, and the raw order-by-question margin favored the intended sense in 43 of 48 early and 37 of 48 late branches. All four margins agreed with the known sense on 9 of 12 early and 4 of 12 late positives. Greedy output chose A in 29 of 48 early branches and 35 of 48 late branches, against 24 of 48 correct answers placed at A in each phase. The averaged diagnostic leaves order sensitivity open. On the same ambiguous pitcher input with identical token IDs, the probe score shifted from −0.996 early to +0.164 late when only the prototype bank changed, crossing the zero equal-similarity reference. Changes across the two banks cannot identify revision without further validation. [Independent review](../../reviews/p4-result-v2.md).

## Execution and audit

The single granted FP16 run completed all 36 rows at clean commit `eb69731` using the [frozen pinned model and inputs](../../p4-instrument-v2.md). The tokenizer and broken controls passed before weight loading. The elapsed time was 31.97 seconds. Windows available memory started at 9.27 GiB against the 9 GiB startup floor and reached a 6.40 GiB minimum against a 3.5 GiB passage stop. Peak private commitment was 4.29 GiB against the 5 GiB cap. Peak working set was 2.39 GiB against the 3 GiB cap. PyTorch reserved 1.00 GiB on the 8 GiB RTX 3070. The GPU lock was free before and after the run. [Manifest](cuda-manifest.json) and [resource telemetry](cuda-media.json).

`E:/ic-data/p4-v2-cuda-media-launch.ps1` checked the shared lock and startup headroom. `E:/ic-data/p4-v2-cuda-media-grant.py` imposed Windows process limits and checked for an available-memory stop after the atomic passage write. It invoked the existing loader, thresholds, and scoring paths. The launcher hash was `fe9d4dd5967b59158d3f0c13dc36aa69c309c65a358776f48a4f74dde1108018`. The adapter and its Windows definitions are fingerprinted in the resource telemetry. Raw events, model state files, and console logs stay in `E:/ic-data`.

The independent model-free audit checked the fingerprints and recalculated the gate from token probabilities and probe cosines. It matched the saved summary. The event SHA-256 is `f41f300fc19df94e9435151097edbff175048b209794b261856757156e4e4531`.

```powershell
& E:/ic-data/venv/Scripts/python.exe pilot/tests/audit_v2_calibration.py E:/ic-data/p4-v2-cuda-calibration
```

The [2 GiB loader checks](../p4-v2-cuda-preflight.md) remain a separate resource record. Their failures yielded no data. This complete batch is an instrument result, with manipulated histories, reports and confirmation material still unrun.
