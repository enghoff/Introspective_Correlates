# One owner-directed coordinated readiness window for the referent/payload study

30 November 2026. **Status: draft pending focused criticism.** Execution-only amendment directed by the owner. The [scientific protocol](referent-payload-development-v1.md), SHA256 `bbe54f41d4f078a6e5feddfa6069d60f2dcaccd76d5edf5a3ad80393a8783bd9`, stays byte-identical and immutable. So do its 141 instrument controls, its material, criteria, extraction, stopping counts (32 degenerate / 128 failed-clear-check / 788 complete calls) and runtime guards. This amendment overrides one sentence of the [first resource supplement](referent-payload-resource-disposition-v1.md), "No automatic further window …", for exactly one more readiness window. It also overrides that supplement's statement that both standard-loading windows are consumed.

## Why

Both earlier windows withheld with zero model output (0/61 samples at ≥ 8.5 GiB; 6.287-6.720 and 6.355-6.768 GiB), so there is no scientific value that a further window could select on. The only obstacle has been free RAM on this shared laptop. The reviewed standard loader fits the time budget comfortably: earlier local runs took 0.2-0.5 s per call, while the [mapped engineering path](results/mapped-cpu-preflight-v1-attempt2/README.md), now closed, was memory-light but too slow.

The owner asked whether the problem was solely RAM. The owner directed that, if it is, resources be obtained locally, through MEDIA, or by renting a pod or instance. The owner also directed resource allocation through the Perception orchestrator, under that orchestrator's allocation rules. The orchestrator allocated this laptop, at no cost, for a 40-minute window opening when Perception's heavy local job ends (expected about 21:10 IST). It will hold heavy Perception work off the laptop until this project reports done. Any rental requires the owner's direct approval to the orchestrator, and the orchestrator will price it if the laptop reads under 9 GiB.

## Disposition

Allow exactly **one additional fresh readiness window** for the unchanged study, at the fixed output `D:/ic-data/referent-payload-v1-qwen15-resource2`. Run it only with `D:/ic-data/venv/Scripts/python.exe -B pilot/reference/launch_referent_v1_resource2.py D:/ic-data/referent-payload-v1-qwen15-resource2`, in the foreground and one invocation at a time, after the orchestrator's window notice. Earlier referent launchers are prohibited for any output in this instance.

The window and run keep the study's own conditions:

- the 8.5 GiB readiness helper: 61 samples over at least 30 seconds, every sample at least 8.5 GiB available;
- final checked age at most 15 seconds before spawn;
- clean, unchanged source and commit;
- one child, with an 1,800-second external cap and 0.2-second monitoring;
- private and peak working set each below 6 GiB, and system available memory at least 4 GiB.

The wrapper is a port of the reviewed [mapped resource wrapper](mapped-cpu-resource-disposition-v1.md) design and inherits its safeguards. In short:

- **Spot gate.** The window starts only after a same-measurement spot reading of at least **9.0 GiB**, taken immediately before it.
- **Spot log.** Every spot is appended and flushed to `…-resource2-spots.jsonl` before any decision. A failing spot consumes nothing.
- **Reservation.** A passing spot writes an exclusive reservation file and consumes the window even if the window is interrupted. Neither record may ever be deleted or edited.
- **Schedule.** At most eight spot readings, at least five minutes apart, measured before 2 December 2026 00:00 IST.
- **Single window.** The wrapper refuses any other output name, and refuses if any `referent-payload-v1-qwen15-*-headroom.json` other than the two withheld windows exists.

Cumulative maxima for this study are three readiness windows, **one actual model attempt and 788 scientific calls**.

## Outcomes

A completed child follows the original scientific decision rules unchanged and receives the protocol's trusted-digest audit plus a fresh independent raw result review. An incomplete or invalid child is preserved and diagnosed distinctly, with no semantic claim and no relaunch.

If the window withholds or the spot schedule is exhausted, preserve the zero-output record. The next step is then the owner's rental decision through the orchestrator. Rental would mean a Windows instance, because the frozen child's resource guard uses Win32 APIs; a Linux pod would need a reviewed port. Any such run on a different machine needs its own prospective execution amendment, with pinned environment and digest-verified weights.

## Software and review

`pilot/reference/launch_referent_v1_resource2.py` differs from the reviewed `launch_mapped_cpu_v1_resource.py` only in its constants and messages:

- this supplement, the prior supplement and the base protocol;
- the referent child and the 1,800-second cap;
- the 8.5 GiB readiness helper and floor;
- the fixed output name and the prior-window set;
- the 9.0 GiB spot floor;
- the "neural inference" status line;
- its own bound-source list, which equals the first resource wrapper's list plus this supplement and the new wrapper.

The study's own child audit checks child artifacts only. The receipt, spot log and reservation are checked in the independent result review.

`pilot/tests/check_referent_resource2_launch.py` reruns all 23 mocked launch cases against the port. That count includes the eight original launch cases, interrupted-window and deleted-record re-runs, the cap, spacing and deadline, the exact status line and a deliberately broken floor. The owner's default reviewer is Codex. A focused review is pending.
