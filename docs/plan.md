# Project plan

Updated 2026-11-28. This project tests whether model self-reports causally track interpretive revisions. The current development experiment stops at verifying two histories for identical input. No confirmation set has been created or evaluated.

| ID | Task and deliverable | Depends on | Status |
|---|---|---|---|
| P0 | Initialize proposal, audit research skills and record working arrangements | — | Done |
| P1 | Compare closest primary literature and select pilot model | P0 | Done. [Novelty challenge](novelty-challenge.md) |
| P2 | Freeze stimuli design, readouts and instrument controls | P1 | Design reviewed and revised before scoring |
| P3 | Implement local harness, calibrate and obtain instrument review | P2 | Done. 11 of 12 calibration passages and all controls passed |
| P4 | Run all eight same-text history pairs under frozen scoring | P3 | CPU batch stopped at shared-memory floor. CUDA profile pending calibration |
| P5 | Pilot self-report and specificity controls | P4 | Planned |
| P6 | Register a reviewed confirmation protocol and seal families | P5 | Planned |
| P7 | Confirm and replicate where warranted | P6 | Planned |
| P8 | Review claims and seek owner decision on submission | P7 | Planned |

## Current handoff

The first result to seek is a preference reversal and confirmation for the same input and correct final answer, supported by behavioral and representation readouts. Start with the frozen [P4 protocol](pilot-protocol-v1.md). The [design review](reviews/p4-design-v1.md) is saved. The separate calibration passed. Its [results](results/p4-v1/README.md) and the [instrument review](reviews/p4-instrument-v1.md) are saved. The first history batch stopped at the Windows memory floor after one pair was written. The partial output is preserved unread. Next calibrate on the RTX 3070 under the predeclared CUDA profile, then run the eight development pairs and obtain result criticism. If the CUDA profile cannot qualify, use bounded CPU slices with a predeclared completion ledger and no repeated pair scoring. Below the feasibility threshold, record which instrument failed and freeze a fresh redesign. After two unsuccessful redesigns, consider a different route.

Pinned Qwen2.5-0.5B-Instruct weights and Windows CPU environment are under `E:/ic-data`. Git and the WSL lock check now work following the owner's access change. The Windows FP32 result artifacts and the pinned weights are under `E:/ic-data`. The native CUDA environment is being provisioned under `E:/ic-data/venv/cuda`. The GPU is unreserved. The latest protocol and source commit is `cba48cb`. No external spending is approved or needed for this phase.

## Initial publication forecast

The proposal recorded subjective forecasts of 60% for eventual workshop or conference acceptance and 20% for a main-track ACL or NeurIPS paper, contingent on competent execution. These are judgments, not acceptance statistics. Existing discoveries have narrowed the novelty claim. Revisit the forecast after actual manipulation and specificity evidence. A bounded null can be valuable if instrumentation and precision support it.
