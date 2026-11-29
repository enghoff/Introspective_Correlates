# Project plan

Updated 2026-11-28. This project tests whether a model's self-report causally tracks a change in interpretation. The completed P4 v1 development run tested the history instrument and manipulation. It produced one same-text contrast with opposite early senses and the same correct final preference under both readouts, and zero pairs meeting all frozen checks.

| ID | Task and deliverable | Depends on | Status |
|---|---|---|---|
| P0 | Initialize proposal, audit research skills and record working arrangements | — | Done |
| P1 | Compare closest primary literature and select pilot model | P0 | Done. [Novelty challenge](novelty-challenge.md) |
| P2 | Freeze stimuli design, readouts and instrument controls | P1 | v1 done and independently reviewed |
| P3 | Implement local harness, calibrate and obtain instrument review | P2 | v1 passed on CPU and CUDA, 11/12 and all nine checks on each |
| P4 | Demonstrate matching text and final answer with two verified histories | P3 | v1 complete, 0/8 qualifying. v2 calibration failed at 8/12 early and 6/12 late versus 10/12 required in each phase |
| P5 | Pilot self-report and specificity controls | P4 | Gated on qualifying histories across families and final senses |
| P6 | Register a reviewed confirmation protocol and seal families | P5 | Planned |
| P7 | Confirm and replicate where warranted | P6 | Planned |
| P8 | Review claims and seek owner decision on submission | P7 | Planned |

## Handoff

The [completed result](results/p4-v1/README.md) and [fresh result criticism](reviews/p4-result-v1.md) account for all eight CUDA pairs and the resource-interrupted one-pair CPU batch. Wax seal was the only pair with verified opposite early preferences and a jointly correct late answer in both donor arms. It missed the 2-nat final comparability bound by 0.0234 nats on one question. Every early greedy answer for this pair used the A token, and the two late readouts disagreed or were unresolved in four of eight clean/sham comparisons. No self-reports or confirmation material were evaluated.

The [completed v2 calibration](results/p4-v2/README.md) recovered the known sense jointly on 8/12 early and 6/12 late passages, below the 10/12 gate in both phases. All six repeatability controls passed. The semantic questions disagreed before neutral correction on six passages, and the representation missed four different cases. The [independent review](reviews/p4-result-v2.md) confirmed the frozen failure and found a probe preference reversal on identical text when the prototype bank changed. The result covers three authored calibration families and leaves model self-report untested.

The [second redesign proposal](p4-instrument-v3-proposal.md) selects one final lexical calibration on the pinned Qwen model, with topic-matched assignment swaps, crossed wording and a common phase probe. The [independent critique](reviews/p4-v3-proposal.md) led to companion assignments and explicit invariance checks. Scorer fixtures passed and tokenizer preflight covered the full three-family draft. The blinded exact truth audit agreed on all 36 paired passages and 24 anchors. The [frozen Linux CUDA protocol](p4-instrument-v3-execution.md) and its model-free ledger fixtures are ready for the single granted calibration when the launch conditions hold. If it fails, reassess the syntax route before further trials. V2 remains the latest scored calibration.

The 2 GiB [startup failures](results/p4-v2-cuda-preflight.md) and the 32-second completed RTX 3070 batch are distinct records. The completed run peaked at 4.29 GiB private commit and 2.39 GiB working set under the revised grant. The audit and independent review are complete. Historical Windows artifacts and runtime companions live under `E:/ic-data`.

The owner moved all model loads and substantial jobs to the `perception` WSL distro under `/data/ic`, with a written MEDIA grant for each setup, download and run. Windows is reserved for editing, Git and brief model-free checks. The CPU environment bootstrap succeeded using the verified bundle mounted from E:. The clean WSL checkout is at `de01908` and the Python 3.12.3 environment passed the 24-package consistency check. The first direct clone stopped for missing GitHub authentication. Future checkout refreshes can fetch the Windows editing copy through `/mnt/z`. The staged weights passed all five archived hashes. The CUDA environment at `/data/ic/venv-cuda` has the pinned `torch==2.6.0+cu124` stack and passed its 38-package check. The GPU and CPU grants require separate, sequential runs and fresh startup measurements. [MEDIA workflow](../pilot/README.md#media-execution).

## Initial publication forecast

The proposal recorded subjective forecasts of 60% for eventual workshop or conference acceptance and 20% for a main-track ACL or NeurIPS paper, contingent on competent execution. These are judgments. The retained novelty is a causal test of access to a revision trace with early-state retrieval challenged. The v1 pilot established an operational lead and exposed measurement limitations. It gives too little evidence to update the numerical forecast.
