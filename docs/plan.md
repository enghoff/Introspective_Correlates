# Project plan

Updated 2026-11-29. The v3 assignment calibration completed locally and failed: 0/6 qualifying primary pairs in each phase versus 5/6 required. Joint sense recovery was 3/12 early and 1/12 late across three authored families; joint/pair chance is unspecified. Specified implementation and repeatability checks passed, but semantic validity remains unestablished. The lexical route is stopped after two unsuccessful redesigns; model introspection remains untested.

| ID | Task and deliverable | Depends on | Status |
|---|---|---|---|
| P0 | Initialize proposal, audit research skills and record working arrangements | — | Done |
| P1 | Compare closest primary literature and select pilot model | P0 | Done. [Novelty challenge](novelty-challenge.md) |
| P2 | Freeze stimuli design, readouts and instrument controls | P1 | v1 done and independently reviewed |
| P3 | Implement local harness, calibrate and obtain instrument review | P2 | v1 passed on CPU and CUDA, 11/12 and all nine checks on each |
| P4 | Demonstrate matching text and final answer with two verified histories | P3 | v1 complete, 0/8 qualifying. v2 and v3 calibration failed. v3: 0/6 qualifying pairs in each phase versus 5/6 required; lexical redesign stopped |
| P5 | Pilot self-report and specificity controls | P4 | Gated on qualifying histories across families and final senses |
| P6 | Register a reviewed confirmation protocol and seal families | P5 | Planned |
| P7 | Confirm and replicate where warranted | P6 | Planned |
| P8 | Review claims and seek owner decision on submission | P7 | Planned |

## Handoff

The [completed result](results/p4-v1/README.md) and [fresh result criticism](reviews/p4-result-v1.md) account for all eight CUDA pairs and the resource-interrupted one-pair CPU batch. Wax seal was the only pair with verified opposite early preferences and a jointly correct late answer in both donor arms. It missed the 2-nat final comparability bound by 0.0234 nats on one question. Every early greedy answer for this pair used the A token, and the two late readouts disagreed or were unresolved in four of eight clean/sham comparisons. No self-reports or confirmation material were evaluated.

The [completed v2 calibration](results/p4-v2/README.md) recovered the known sense jointly on 8/12 early and 6/12 late passages, below the 10/12 gate in both phases. All six repeatability controls passed. The semantic questions disagreed before neutral correction on six passages, and the representation missed four different cases. The [independent review](reviews/p4-result-v2.md) confirmed the frozen failure and found a probe preference reversal on identical text when the prototype bank changed. The result covers three authored calibration families and leaves model self-report untested.

The [v3 calibration](results/p4-v3/README.md) completed all 72 planned rows on local CPU BF16 at 14aba16. Primary behavior recovered 5/12 known senses and the representation 6/12 in each phase (binary chance 50%); both were correct on 3/12 early and 1/12 late. All eighteen primary-plus-companion pairs retained the same probe sense across their opposing truths. All six repeats and three cross-phase checks had zero differences. The raw-artifact auditor reproduced the saved failure; [independent claim criticism](reviews/p4-result-v3.md) limits this to failed qualification, not general assignment inability or negative introspection. Raw outputs and prototypes remain at D:/ic-data/p4-v3-local-calibration; small manifests and scores are retained in the result record.

The [route reassessment](p4-route-reassessment.md) honors the two-redesign stopping rule. Next action: author and independently audit a fresh syntax known-answer comprehension ledger on the existing pinned Qwen, with balanced truth and answer-wording controls; freeze its eligibility, gates and stopping condition before inference. Qualify comprehension before training a separate structural readout or manipulating histories. The published Pythia syntax route is a mechanism-reproduction candidate, not an automatically qualified reporter. No new model, SAE, probe, dataset access or paid commitment is assumed. The earlier claim that the external code repository declares MIT is unsubstantiated; verify reuse terms before incorporating it.

The 2 GiB [startup failures](results/p4-v2-cuda-preflight.md) and the 32-second completed RTX 3070 batch are distinct records. The completed run peaked at 4.29 GiB private commit and 2.39 GiB working set under the revised grant. The audit and independent review are complete. Historical Windows artifacts and runtime companions live under `E:/ic-data`.

The owner's 29 November instruction authorizes local work for now, superseding the earlier WSL-only policy for this session. The isolated D:/ic-data/venv uses CPython 3.12.10 and the pinned pilot libraries; all 25 package dependencies passed consistency checks. The public pinned weights were downloaded without credentials and verified against their retained digest. The complete CPU calibration took 285.375 seconds, below the 840-second guard, with no resource stop. No paid compute was used. The historical MEDIA bootstrap, pending stage request and E: artifacts remain historical records; they were not inherited as local resources or grants. Returning to MEDIA requires the written-grant workflow in [pilot/README.md](../pilot/README.md#media-execution).

Sync reconciliation: remote commits `544a03b` and `1fa5ab1` independently prepared the [78-row CUDA execution](p4-instrument-v3-execution.md), [truth audit](reviews/p4-v3-rendered-truth.md), staged weight checks and a pinned 38-package CUDA environment. Those preparations are preserved, with no scored CUDA result in the fetched commits. They supersede the older pending-staging status as a historical preparation record; they do not authorize a new launch in this local session. The local artifact has 72 outer rows with six nested repeats, hence the same 78 measurement calls. Keep the implementations and profiles distinct: `ledger.py`/`run_calibration.py` retain the remote reducer, while `local_ledger.py`/`qualify.py` retain the local reducer. Both model-free reducer fixtures passed after integration. The local measured source remains commit `14aba16` and an exact hash-checked snapshot beside its raw artifacts. These already scored families are not fresh qualification or confirmation material for a later CUDA run.

## Initial publication forecast

The proposal recorded subjective forecasts of 60% for eventual workshop or conference acceptance and 20% for a main-track ACL or NeurIPS paper, contingent on competent execution. These are judgments. The retained novelty is a causal test of access to a revision trace with early-state retrieval challenged. The v1 pilot established an operational lead and exposed measurement limitations. It gives too little evidence to update the numerical forecast.
