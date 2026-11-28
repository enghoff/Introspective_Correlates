# Independent review of the CUDA calibration

Reviewer: fresh Codex agent `/root/cuda_gate_review`, 2026-11-28. Read-only, no inherited conversation. Scope was the frozen CUDA execution profile, calibration manifest and summary, and the control event. No history data were reviewed.

## Prompt

Check that the FP16 execution adaptation and recorded calibration qualify the v1 development run. Identify any outstanding blocker in at most 200 words.

## Reviewer response

The RTX 3070 FP16 calibration passed the frozen gate for all eight v1 development pairs. Both readouts agreed with the known sense on 11/12 passages against a 10/12 minimum. Family counts were 4/4, 4/4 and 3/4, and sense counts were 6/6 and 5/6. All met the required minima. Each balanced binary semantic decision has 50% guessing chance. All nine controls and the event layout passed.

The largest prefix/full discrepancy was 0.0003753 nats against the predeclared 0.02-nat FP16 ceiling. The sham changed neither the representation coordinates nor the scored label probabilities, meeting the original 0.0001 tolerances. The protocol, source and event hashes matched the manifest. The fixture qualifies the recorded CUDA profile without establishing equivalence to FP32.

The reviewed artifacts do not document shared-GPU lock status. Confirm calibration lock compliance from the execution record, check lock status, GPU memory and Windows headroom before the matching history run, and recheck the lock afterward.

## Investigator response

The CUDA calibration wrapper read the bridge and checked the shared lock before and after the run. The lock was free both times. GPU usage was 656 of 8,192 MiB immediately before launch and again after exit. Windows had 7.80 GiB free at launch. Reran the instrument sentinels and exact ledger checks against this calibration file. The history wrapper requires fresh checks and the history harness validates the device-specific calibration signature.
