# One additional mapped-engineering readiness window

30 November 2026. **Status: draft pending independent criticism.** Investigator execution-only disposition under the owner's standing local-compute and continuation instructions. The frozen [engineering preflight protocol](mapped-cpu-preflight-v1.md), SHA256 `2b7fdf91e581752f900325c1d29d8a84f7142a623b0b73b189c49ad630b79d81`, remains immutable. This supplements only its consumed one-window readiness policy. It changes no loader, input, trim schedule, parity or planning criterion, resource guard, timeout, child source or stopping count, and it grants no scientific study call.

## What happened

The single permitted window at clean `89aea65` completed 61 samples over 30.047 seconds; 30/61 met the 6.0 GiB floor, range 5.889889-6.207737 GiB. The receipt says `model_launched:false`, and no output directory, child log or terminal exists, so 0/3 engineering forwards and 0/788 scientific calls occurred. Preserve window SHA256 `7198dc92d00bffeeb0d20033577721adac75e5f44f07b8dbb960dafa13d77028` and receipt SHA256 `5ad0f038acbab68a259bf14e3961abfb78376fae5b88777f8ddbf296fe4c2b91` ([record](results/mapped-cpu-preflight-v1-withheld/README.md)). No model value exists that a further window could select on.

## Rejected alternative: a tighter 1.5 GiB profile at a 5.75 GiB floor

The earlier plan raised a separate profile with a 1.5 GiB process cap and readiness 4 + 1.5 + 0.25 = 5.75 GiB. Reject it. The base protocol already fixes any later scientific readiness floor at no lower than `max(6.0, ceil_to_quarter_GiB(4.0 + observed_peak + 0.5))`, so even a perfect engineering pass at 5.75 GiB could not produce a usable study floor below 6.0 GiB. A machine that cannot sustain 6.0 GiB for 30 seconds cannot launch the study either. The lower floor would also follow an exposed readiness failure, which the base protocol rules out, and a 1.5 GiB cap is unmeasured for this model, so it adds guard-exit risk without unlocking anything.

## Changed condition

Free memory on this shared machine moves with other applications. The engineering window ran while separate user workloads were active; at 19:28 IST a native query returned 7.015 GiB free (Windows `FreePhysicalMemory`; the performance counter gave 7.088 GiB available, of which 6.758 GiB was standby cache). Earlier, an 18:48 spot reading of 9.654 GiB preceded a window of 6.355-6.768 GiB, so a spot reading alone does not predict sustained headroom. Other applications are left alone; no resource entitlement is inferred.

## Disposition

Allow exactly **one additional fresh readiness window** for the unchanged engineering preflight, at named output `D:/ic-data/mapped-cpu-preflight-v1-attempt2`, using the same readiness helper, child, loader, inputs and guards: 61 samples over at least 30 seconds, every sample at least 6.0 GiB free, final checked age at most 15 seconds before spawn, clean unchanged source and commit at spawn, one child, 120-second external cap, 0.2-second monitoring, private and peak working set each below 2.5 GiB, and system free at least 4 GiB.

The window starts only after a same-helper spot reading of at least **7.0 GiB** taken by the wrapper immediately before the window. That margin is 1.0 GiB above the floor, more than twice the largest within-window spread seen in the three earlier windows (0.318-0.433 GiB). A spot reading below 7.0 GiB writes no reserved file and consumes no window; every spot reading, passing or not, is appended to `D:/ic-data/mapped-cpu-preflight-v1-attempt2-spots.jsonl` so none is hidden. The investigator may re-invoke the wrapper later, but the wrapper never loops: each invocation takes one spot reading and either stops or runs the single window.

Cumulative maxima for this engineering instance are two readiness windows, **one child and three engineering forwards**. No further window, floor change, trim-frequency change, runtime extension or automatic retry follows from this disposition.

## Outcomes

If the new window withholds, preserve a second zero-output engineering withholding and close local mapped-engineering windows under this disposition. The conclusion then is that this shared machine does not sustain 6 GiB while other workloads run, and the next step is reassessment, not another window.

If the child is incomplete, times out or trips a guard, preserve it and close this mapped instance without a semantic or engineering-parity claim. A complete child is judged only by the mandatory combined audit, using the resource variant `pilot/reference/adjudicate_mapped_cpu_v1_resource.py --audit OUTPUT --manifest-sha256 EXTERNAL_DIGEST`, and then a fresh independent outcome review. A full parity/resource/planning pass permits only consideration of a separately specified scientific execution amendment, with its own prospective readiness floor no lower than the base formula gives.

## Software

`pilot/reference/launch_mapped_cpu_v1_resource.py` is a copy of the reviewed wrapper with three changes: it requires this supplement to be frozen, adds the spot precondition and spot log, and binds this supplement plus both resource scripts in its receipt alongside every original source digest. `pilot/reference/adjudicate_mapped_cpu_v1_resource.py` runs the unchanged reviewed adjudicator with the resource wrapper's source set and child command. Both live outside `pilot/mapped/`, so the original wrapper's bound source set and every original file stay byte-identical. The original eight mocked launch and twelve adjudication cases are rerun against the resource variants, with added spot-precondition cases. This is investigator authority within the owner brief, not independent review approval.
