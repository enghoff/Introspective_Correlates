# One owner-directed coordinated readiness window for the referent/payload study

30 November 2026. **Status: frozen before neural inference.** Execution-only amendment directed by the owner, frozen after a focused independent review whose findings were repaired. The [scientific protocol](referent-payload-development-v1.md), SHA256 `bbe54f41d4f078a6e5feddfa6069d60f2dcaccd76d5edf5a3ad80393a8783bd9`, stays byte-identical. Its 141 instrument controls are unchanged, as are its material, criteria, extraction, stopping counts (32 degenerate / 128 failed-clear-check / 788 complete calls), 1,800-second cap and runtime guards.

## What this overrides

This is the **third** readiness window for the study. It is an explicit exception to the following records, all preserved unedited:

- **Base protocol.** "A failed readiness window withholds this one attempt; no busy retry" and "One fresh 61-sample readiness window … At most one guarded neural attempt, no automatic retry" (lines 117 and 142).
- **First resource supplement.** "No automatic further window" in the [first resource supplement](referent-payload-resource-disposition-v1.md).
- **Second withholding record.** The decision "both authorized standard-loading windows consumed" in the second withholding's [README](results/referent-payload-v1-withheld-resource1/README.md) and [manifest](results/referent-payload-v1-withheld-resource1/manifest.json).
- **decisions.md.** The 30 November entry's "no third retry".

Still only **one** neural attempt is allowed. Cumulative maxima are three readiness windows, one model attempt and 788 scientific calls.

## Authority

AGENTS.md says to keep study stopping rules intact. This exception changes a readiness-window count, after two windows that produced zero model output, so no scientific value exists that it could select on. It changes no scientific stopping rule or resource guard.

The owner directed it on 30 November. Asked how the study should proceed after the mapped path closed, the owner replied: "is this solely a RAM issue? - if so and the local system and media can't handle it, rent a pod". The owner then wrote: "please resolve resource issues with the orchestrator agent, it needs to let you rent a pod or aws instance if no local resources are available, it has rules for how to allocate almost any job". The investigator answered that the obstacle is solely RAM. Both quotations are recorded in [decisions.md](decisions.md). If the owner disagrees with this reading, the amendment is void and nothing launches.

## Allocation (orchestrator notice, verbatim)

> Allocation: this laptop, free of charge, in a 40-minute window that opens when Perception's one heavy local job ends, expected about 15:40Z (21:10 IST). I will message you with the free-memory reading the moment it ends. State at 15:12:41Z: 7.16 GiB free, with one Perception job running (`still_there.py look ... ordinary ... --device xpu`, pid 34920, 2.0 GiB plus the integrated GPU's shared memory, started 20:35 IST). When it ended last time the reading went to 9.2-9.7 GiB, so 9 GiB is likely but thin; other applications on the laptop hold the rest and are not mine to close. From the job's end I hold all heavy Perception work off the laptop for 40 minutes: the two agents that could start local work have standing instructions to ask me first, and I will refuse until you report done. As before, that is an instruction, not a lock; your own guard is the protection. I will not rent a machine for this on a relayed instruction: spending money is the owner's decision and has to come to me from the owner directly, and this job is outside Perception's budget. If the laptop reads under 9 GiB after the job ends, I will tell you the reading and put the rental question to the owner with a price (a Windows instance on AWS for an hour is on the order of a dollar or two) rather than launch it.

## Why the standard loader

The base protocol's own planning comparator is 684.42 seconds for the 788 calls, about 0.87 seconds per call, against the 1,800-second cap. The protocol labels this "planning, not measured new-study throughput". The earlier routing run's 0.35 seconds per call at 6-10 tokens is likewise not measured throughput for this study. The [mapped path](results/mapped-cpu-preflight-v1-attempt2/README.md), now closed, was memory-light but projected over its own 1,500-second planning limit.

## Disposition

Allow exactly **one additional fresh readiness window** at the fixed output `D:/ic-data/referent-payload-v1-qwen15-resource2`. Run it only with `D:/ic-data/venv/Scripts/python.exe -B pilot/reference/launch_referent_v1_resource2.py D:/ic-data/referent-payload-v1-qwen15-resource2`, in the foreground and one invocation at a time. The earlier referent launchers (`launch_referent_v1.py`, `launch_referent_v1_resource.py`) are prohibited for any output in this instance; they cannot block themselves, because they are frozen bound source.

The window and run keep the study's own conditions:

- the 8.5 GiB helper: 61 samples over at least 30 seconds, every sample at least 9,126,805,504 B available;
- final checked age at most 15 seconds;
- clean, unchanged source and commit;
- one child, with an 1,800-second cap and 0.2-second monitoring;
- private and peak working set each below 6 GiB, and system available memory at least 4 GiB.

**Spot timing within the hold.** Spot readings are taken only after the orchestrator's notice that the hold has begun. At most **two** spot readings are taken per hold, at the notice and five minutes later, so that a passing spot leaves at least 30 minutes of the 40-minute hold for the window and child. If neither passes, nothing is consumed. The investigator reports the readings to the orchestrator, and the next step is the owner's rental decision or a later hold.

The 9.0 GiB spot floor (9,663,676,416 B) gives a 0.5 GiB margin over the 8.5 GiB window floor. The observed drops from first sample to window minimum were 0.022-0.291 GiB. This is a heuristic to avoid wasting the window, not a prediction. At the 20:03 IST hold the wrapper's own spot read 8.978 GiB, which would have failed this gate, so a failed spot is a real possibility.

The investigator takes no off-log memory readings to decide timing. Every invocation's console output, including exit-79 spot withholdings, is preserved, and orchestrator notices are quoted verbatim in the result record.

Inherited safeguards from the reviewed [mapped wrapper](mapped-cpu-resource-disposition-v1.md):

- **Spot log.** Every spot is appended and flushed to `…-resource2-spots.jsonl` before any decision.
- **Reservation.** A passing spot writes an exclusive reservation file and consumes the window even if the window is interrupted. Neither record may ever be deleted or edited.
- **Wrapper limits.** At most eight spots in all, at least five minutes apart, before 2 December 2026 00:00 IST. The wrapper refuses any other output name, and refuses if any `referent-payload-v1-qwen15-*-headroom.json` other than the two withheld windows exists.

## Outcomes and adjudication

Run the mandatory combined adjudication before any edit to this file, because the receipt binds its bytes:

`D:/ic-data/venv/Scripts/python.exe -B pilot/reference/adjudicate_referent_v1_resource2.py --audit D:/ic-data/referent-payload-v1-qwen15-resource2 --manifest-sha256 EXTERNAL_DIGEST`

`EXTERNAL_DIGEST` is the exit record's `captured_manifest_sha256`. The adjudicator first runs the study's unchanged child audit, then checks every external record that audit cannot see:

- the receipt identity, the commit against the child manifest, and the bound sources;
- the full readiness window at 8.5 GiB;
- the exact child command, the 1,800-second timeout, exit 0, no timeout, the child reaped, and the console digest;
- pre-spawn freshness;
- the spot log: digest, index, spacing, deadline, the fixed 9.0 GiB floor, commit, an earliest time of 20:30 IST, exactly one passing spot that is the last line, and a gap of 0-60 seconds to the window;
- the reservation;
- the `D:/ic-data` inventory of `referent-payload-v1-*` entries, which may contain only the two withheld windows' records, the preparation and analysis directories, and this attempt's own records.

All three scientific outcomes (degenerate, calibration failed, completed) exit 0. Any external failure marks the attempt incomplete, with no semantic claim.

A completed valid child follows the original scientific decision rules unchanged and receives a fresh independent raw result review, with Codex as default and Claude as fallback. An incomplete child is preserved and diagnosed distinctly, with no relaunch.

If the spots or the window withhold, preserve the zero-output record and report it to the orchestrator. The next step is the owner's rental decision through the orchestrator. Rental would mean a Windows instance, because the child's guard uses Win32 APIs, and it needs its own prospective execution amendment with a pinned environment and digest-verified weights.

Any resource-guard pass is conditional on the spot gate and the orchestrator hold.

## Software and review

`pilot/reference/launch_referent_v1_resource2.py` ports the reviewed `launch_mapped_cpu_v1_resource.py`. It differs in four ways:

- **Constants.** This supplement, the prior supplement, the base protocol, the referent child, the 1,800-second cap, the 8.5 GiB helper and floor, the fixed output, the prior-window set, the 9.0 GiB spot floor and the "neural inference" status line.
- **Window glob.** A broader single-window glob, `referent-payload-v1-qwen15-*`.
- **Helpers.** Inlined `sha`/`save` helpers, identical in logic.
- **Bound sources.** An explicit bound-source list equal to the first resource wrapper's list, with that wrapper replaced by this wrapper and its adjudicator, plus this supplement.
  - That list binds the child entry point and `referent_resources.py` but not every file the child imports. The remaining files are tracked in git and covered by the clean-tree and unchanged-HEAD checks before the spot and at spawn.
  - The child's own manifest binds its sources, except `pilot/analyze.py`, a gap that predates this amendment.
  - The receipt drops the first wrapper's `legacy_helper_note`. The helper still hashes the historical priming note, which grants nothing.

`pilot/reference/adjudicate_referent_v1_resource2.py` lives outside `pilot/referent/`, so the child audit's source inventory is unchanged.

Mocked controls:

- **`check_referent_resource2_launch.py`, 26 cases.** All 23 ported launch cases, plus a constants control pinning the floor, cap, child, deadline, spot rules, output and prior windows to the helper, guard and child profile. Also an exact child-command check and a refused unfrozen base protocol.
- **`check_referent_resource2_adjudication.py`, 35 cases.** All 32 ported adjudication cases, plus allowed preparation directories, a changed timeout field and elapsed time at the cap.
- **Mutation.** The reviewer's five previously undetected mutations (floor 6 GiB, cap 18,000 s, deadline 2027, the 0.5B model directory, and the dropped base-freeze check) are now all detected. Removing the external-record checks fails 30 adjudication cases.

The [focused review](reviews/referent-payload-resource-v2.md) was a Claude fallback, because Codex was out of credit until 22:30 IST. Its high-priority findings were repaired as described here. This freeze is investigator action on owner direction, not independent review approval.
