# Mapped-CPU preflight: exact and small, but too slow for the frozen budget

30 November 2026. **All 3/3 engineering forwards completed. Mapped loading reproduced the retained reference exactly, and its process-attributed memory peaked at 0.454 GiB. But the fixed 788-call planning estimate is 1,756.9 seconds against a 1,500-second limit, so the mapped execution path closes for the frozen study budget.** These are deterministic engineering measurements on one installed model, with no chance value, sampling interval or semantic content. No scientific study call was made (0/788).

## What ran

This was the single additional window allowed by the [resource amendment](../../mapped-cpu-resource-disposition-v1.md) to the frozen [engineering protocol](../../mapped-cpu-preflight-v1.md), launched at clean `48358a26ab0bab39bfa66c325b7f32a392ba3ee5`. The Perception orchestrator coordinated the timing; its notices are quoted below.

| Step | Time (IST) | Measured | Requirement |
|---|---|---|---|
| Spot reading (1 of at most 8) | 20:04:00.138 | 9,639,919,616 B (8.978 GiB) | ≥ 7.0 GiB |
| Readiness window | 20:04:00.145–20:04:30.169 | 61/61 samples ≥ 6.0 GiB; 8.98 to 9.60 GiB available (9,639,817,216 to 10,308,800,512 B) | all 61 ≥ 6.0 GiB |
| Readiness age at the pre-spawn check | | 0.188 s | ≤ 15 s |
| Launcher interval enclosing the child | 20:04:30.241–20:05:33.514 | exit 0, 63.281 s (includes about 0.11 s of pre-spawn checks), not timed out, reaped | < 120 s |

The wrapper exited 0. The mandatory [combined adjudication](manifest.json), run before any edit to the disposition, produced its JSON verdict with an empty stderr; its exit code was printed as 0 but not retained in a file. It reproduced the child's decision, `close_mapped_execution_instance`. Every external binding check passed: one spot, zero failed spots, spot-to-window gap 0.007 s, a matching reservation, and no sibling attempt.

## Engineering results

| Measure | Result | Criterion |
|---|---|---|
| Baseline parity, 10 × 151,936 = 1,519,360 BF16 logits vs. the retained cache-preflight raw | exact, max abs delta 0 | exact |
| Repeat parity, calls 2 and 3 (29 tokens; full logits plus block-14/24 vectors, 4,409,216 values each) | exact, max abs delta 0 | exact |
| Parameter storage | 339/339 parameters mapped (338 checkpoint tensors plus the tied head); rotary on CPU; unchanged after the calls | all |
| Owned-process trims | 88/88 (1 at construction + 29 per call × 3), 1.660 s total | all 88 |
| Native peak working set / sampled maximum private | 487,526,400 B (0.454 GiB, 18.2% of cap) / 479,637,504 B (0.447 GiB, 17.9%) | each < 2.5 GiB |
| Minimum available memory during the child (sampled every 0.2 s; includes standby cache) | 9,558,396,928 B (8.902 GiB) | ≥ 4 GiB |
| Setup | 53.953 s | reported |
| Forward times, calls 1/2/3 (10/29/29 tokens) | 1.766 / 1.985 / 1.922 s; the long-call maximum is call 2 | reported |
| Planning estimate: setup + 788 × (max(call 2, call 3) + 0.10) + 60 | 1,756.9 s | ≤ 1,500 s **(fails by 256.9 s)** |

Setup is not the binding term. With zero setup, the estimate would still be 788 × 2.085 + 60 ≈ 1,703 s. Meeting the limit with this setup would need each long call at or below 1.659 s, 16.4% less time than measured (a 1.20× speed-up). Even the shortest call, 1.766 s, would give 1,584.4 s. Times come from `time.monotonic`, which on this Python ticks every 15.6 ms. The margin is about 21 ticks per call, so timer resolution cannot change the decision.

## What this means

Read-only mapping with per-block trimming preserves the computation exactly. Process-attributed memory fell to about 18% of the 2.5 GiB cap. That figure understates the RAM the run relied on: trimming moves the 2.875 GiB of clean weight pages into Windows' standby cache, which the available-memory measure counts as free. Available memory fell only 0.70 GiB during the child, so the measured speed depended on roughly 3.3 GiB staying resident. That is close to the standard loader's historical peak working set of 3.23 GiB. Under the frozen budget, though, it is too slow for the 788-call study. The protocol fixed this branch in advance: "If parity passes but this estimate fails, close this proposed execution path for the frozen budget." No trim-frequency tuning, budget change, retry or quantization follows. This is an engineering throughput result, not a semantic or introspection finding.

The slow forwards look like a fixed per-call cost. Almost tripling the input (10 to 29 tokens) raised the time only 12%, and the 88 trims took 1.66 s in total (at most about 0.55 s per forward). The historical standard-loader preflight averaged about 0.33 s per forward on this machine, under different conditions. This points to the pre-specified trim-after-every-block design, not raw CPU speed, so the closure applies to this trim schedule, not to read-only mapping in general. CPU load from other processes and the laptop's power state were not recorded. Timing and memory were measured after an 8.98 GiB spot reading, with other heavy workloads held and the weight file already cached by setup hashing. This is a best case for paging, so the hypothesis, unmeasured here, is that a 6.0–6.5 GiB launch would be no faster.

A resource observation outside this protocol's scope: with Perception's heavy local job finished, every readiness sample sat between 8.98 and 9.60 GiB available. That is above the 8.5 GiB floor that withheld both earlier standard-loader scientific windows, but only by 0.48 GiB at the minimum, which was the first sample. The evidence is one 30-second window under a hold that the orchestrator called "an instruction sent, not a lock". Earlier the same day, a 9.65 GiB spot reading preceded a 6.35–6.77 GiB window. It authorizes nothing by itself. Under its own frozen supplement, the standard-loader study has used both its windows.

## Coordination record (orchestrator notices, verbatim)

19:59 IST, offering a window that the investigator declined because the round-2 repairs were not yet frozen:

> Your window is open now, earlier than I estimated: 9.69 GiB free at 14:29:43Z (19:59:43 IST), and no Perception process over 0.5 GiB is running on the laptop. Perception's heavy job ended a moment before that reading. Its agent is holding off any new heavy local job for 10 minutes, so plan on the window lasting until about 20:09 IST. If your fixes are not frozen and you cannot use it, tell me and I will release the hold and arrange another window when you are ready.

20:03 IST, the notice used for timing:

> No heavy Perception job is running on the laptop: at 14:33:43Z (20:03:43 IST) free memory read 9.21 GiB and no Perception Python process was over 0.3 GiB. Perception starts no heavy local job before 14:41Z (20:11 IST); its one agent with local work has been told so. One caveat for your record: that agent reads my message at its next step, so the hold is an instruction sent, not a lock; your own 4 GiB guard remains the protection.

The investigator took no off-log memory reading between the freeze and the launch. Neither this statement nor the quoted notices is bound by a digest.

## Provenance

The model is Qwen/Qwen2.5-1.5B-Instruct at revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, run on CPU in BF16 with eager attention, four threads and seed 1729. Software: Python 3.12.10, torch 2.6.0+cpu, transformers 4.51.3, safetensors 0.5.3, on Windows 11 10.0.26300.

Three bound sources (`pilot/resources.py` and the two `*_resource.py` scripts) are digested as their CRLF working-tree bytes under `core.autocrlf=true`; git stores LF. Raw outputs (20 MB) stay outside git at `D:/ic-data/mapped-cpu-preflight-v1-attempt2`. The [manifest](manifest.json) records digests of every external record, including the console capture and wrapper exit code.

Analysis command: `D:/ic-data/venv/Scripts/python.exe -B pilot/reference/adjudicate_mapped_cpu_v1_resource.py --audit D:/ic-data/mapped-cpu-preflight-v1-attempt2 --manifest-sha256 9a6366032bc92458d59da1cd244bbfc1211e536e0787c3a5f0c3924d0dd4860f`.

The [fresh independent outcome review](../../reviews/mapped-cpu-preflight-result-v1.md) reconstructed every decisive number from the raw files, found no validity-critical defect, and corrected the interpretation above.
