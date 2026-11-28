# Project plan

Updated 2026-11-28. This project tests whether a model's self-report causally tracks a change in interpretation. The completed P4 v1 development run tested the history instrument and manipulation. It produced one same-text contrast with opposite early senses and the same correct final preference under both readouts, and zero pairs meeting all frozen checks.

| ID | Task and deliverable | Depends on | Status |
|---|---|---|---|
| P0 | Initialize proposal, audit research skills and record working arrangements | — | Done |
| P1 | Compare closest primary literature and select pilot model | P0 | Done. [Novelty challenge](novelty-challenge.md) |
| P2 | Freeze stimuli design, readouts and instrument controls | P1 | v1 done and independently reviewed |
| P3 | Implement local harness, calibrate and obtain instrument review | P2 | v1 passed on CPU and CUDA, 11/12 and all nine checks on each |
| P4 | Demonstrate matching text and final answer with two verified histories | P3 | v1 complete, 0/8 qualifying. v2 calibration ready and resource-blocked |
| P5 | Pilot self-report and specificity controls | P4 | Gated on qualifying histories across families and final senses |
| P6 | Register a reviewed confirmation protocol and seal families | P5 | Planned |
| P7 | Confirm and replicate where warranted | P6 | Planned |
| P8 | Review claims and seek owner decision on submission | P7 | Planned |

## Handoff

The [completed result](results/p4-v1/README.md) and [fresh result criticism](reviews/p4-result-v1.md) account for all eight CUDA pairs and the resource-interrupted one-pair CPU batch. Wax seal was the only pair with verified opposite early preferences and a jointly correct late answer in both donor arms. It missed the 2-nat final comparability bound by 0.0234 nats on one question. Every early greedy answer for this pair used the A token, and the two late readouts disagreed or were unresolved in four of eight clean/sham comparisons. No self-reports or confirmation material were evaluated.

The [v2 boundary-instrument protocol](p4-instrument-v2.md), three new word families and calibration runner are frozen at 96b0b9e after [design review](reviews/p4-instrument-v2-design.md). The previous session stopped on a tokenizer eligibility failure. Two unequal mole answers were repaired before model outputs, and all 72 question instances passed. The guarded BF16 CPU attempt passed preflight then stopped below the 4 GiB Windows floor before loading the model. It created no output directory. The synthetic ledger check also passed. The MEDIA coordinator requires a grant for compute-heavy jobs. A prepared retry watcher was stopped before starting inference. MEDIA granted an interim RTX 3070 check with a 2 GiB host-process ceiling. The [CUDA startup checks](results/p4-v2-cuda-preflight.md) stopped during checkpoint load with both the existing loader and a tensor-streaming diagnostic. They produced zero scores. The bridge now requests a CUDA grant with a budget that covers the earlier measured host peak. A CPU run remains an alternative when MEDIA grants the later window with 7.5 GiB available at startup. The existing CPU runner retains the 4 GiB runtime floor, 6 GiB process cap and 14-minute stop. After a complete batch, run the model-free artifact audit and independently review the 24 positives and six nulls before preparing manipulated histories. The audit recomputes the gate readouts from saved token probabilities and probe cosines, and rejects inconsistent decisions. The exact commands are in the pilot README. After a first successful start, resume an unfinished matching artifact with --resume if needed.

The active source and result commits are on private origin main. Native Windows virtual environments, pinned weights, raw run artifacts and exact local commands live under `E:/ic-data`. Calibration is pending a compatible MEDIA grant. No run, watcher or GPU allocation is active. The successful CUDA history batch took about one minute and used 1.01 GiB of reserved VRAM. Use the native CUDA environment for a short run only after a fresh bridge/lock and host-memory check. Startup hit the 4 GiB Windows floor once; the passing history run started with 7.55 GiB free and stayed above 4.66 GiB. The runner supports continuing a partial, matching ledger. No new money, external work or owner decision is needed for the redesign.

## Initial publication forecast

The proposal recorded subjective forecasts of 60% for eventual workshop or conference acceptance and 20% for a main-track ACL or NeurIPS paper, contingent on competent execution. These are judgments. The retained novelty is a causal test of access to a revision trace with early-state retrieval challenged. The v1 pilot established an operational lead and exposed measurement limitations. It gives too little evidence to update the numerical forecast.
