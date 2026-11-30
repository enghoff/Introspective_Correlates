# One additional mapped-engineering readiness window

30 November 2026. **Status: frozen before installed-model inference.** Investigator execution-only amendment, frozen after two independent criticism rounds with no remaining validity-critical disagreement. This is an **explicit exception** to the frozen [engineering preflight protocol](mapped-cpu-preflight-v1.md), SHA256 `2b7fdf91e581752f900325c1d29d8a84f7142a623b0b73b189c49ad630b79d81`, whose text stays byte-identical. It overrides that protocol's resource sentence "Failed readiness withholds … No lower floor or extra attempt follows an exposed failure" for exactly one further window. It also reverses the closure language in the 30 November withholding entry of [decisions.md](decisions.md) and in the withholding [manifest](results/mapped-cpu-preflight-v1-withheld/manifest.json). The cumulative engineering window count therefore rises from one to two. Loader, inputs, trim schedule, parity and planning criteria, resource guards, timeout, child source and the three-forward limit are unchanged, and no scientific study call is granted.

## Authority

AGENTS.md says to keep study stopping rules, resource limits and confirmation gates intact. This amendment leaves every resource limit intact: the 4 GiB system floor, the 2.5 GiB process caps and the 120-second cap. It also leaves every scientific stopping rule intact. What it changes is a scheduling count in a nonscientific engineering preflight whose only window produced no model output.

On 30 November the investigator told the owner that the next step was one more readiness window under unchanged criteria, gated on a 7.0 GiB spot. The owner then directed the investigator to use Codex as the default reviewer and to coordinate resources for the run with the Perception orchestrator. The investigator reads that as owner direction to proceed with this window under independent review, not as approval of any particular outcome. If the owner disagrees, this amendment is void and the instance closes.

## What happened

The single permitted window at clean `89aea65` completed 61 samples over 30.047 seconds; 30/61 met the 6.0 GiB floor, range 5.889889-6.207737 GiB. The receipt says `model_launched:false`, and no output directory, child log or terminal exists, so 0/3 engineering forwards and 0/788 scientific calls occurred. Preserve window SHA256 `7198dc92d00bffeeb0d20033577721adac75e5f44f07b8dbb960dafa13d77028` and receipt SHA256 `5ad0f038acbab68a259bf14e3961abfb78376fae5b88777f8ddbf296fe4c2b91` ([record](results/mapped-cpu-preflight-v1-withheld/README.md)). No model value exists that a further window could select on.

This is the second "one more window" supplement within about an hour, after the [referent/payload supplement](referent-payload-resource-disposition-v1.md). All three windows that day read between 5.89 and 6.77 GiB free. **No further supplement will be written for this engineering instance.** If this window withholds or the spot schedule below is exhausted, the mapped preflight v1 closes.

## Rejected alternative: a tighter 1.5 GiB profile at a 5.75 GiB floor

The earlier plan raised a separate profile with a 1.5 GiB process cap and readiness 4 + 1.5 + 0.25 = 5.75 GiB. Reject it. The decisive reason is that the 2.5 GiB cap is hard-coded in bound, reviewed child source (`pilot/mapped/mapped_resources.py`, plus `PROFILE` and the audit in `pilot/mapped/run_mapped_preflight_v1.py`). A 1.5 GiB profile is therefore a source change needing its own review, not a resource-only change. In addition, the base protocol fixes any later scientific readiness floor at no lower than `max(6.0, ceil_to_quarter_GiB(4.0 + observed_peak + 0.5))`. An engineering pass at 5.75 GiB could only decouple when the engineering measurement happens from when the study launches. It could not lower the study's 6.0 GiB floor. The 5.75 figure was also framed as derived, but the existing 6.0 GiB floor was not set as 4 + cap + margin (that would give 7.0), so the derivation did not match how the floor was set.

## Changed condition and coordination

The engineering window at 19:15:47 IST ran while the owner's separate Perception jobs were active. A process listing taken in this session at 19:28 IST, not preserved as a file, showed Perception python processes started at 18:50, 19:14, 19:15 and 19:26 IST. At 19:28 IST, Windows `FreePhysicalMemory` gave 7.015 GiB and the performance counter gave 7.088 GiB available, of which 6.758 GiB was standby cache. Those readings were taken off-log and are disclosed here. Earlier, an 18:48 spot reading of 9.654 GiB preceded a window of 6.355-6.768 GiB, so a spot reading alone does not predict sustained headroom.

On 30 November the owner asked this project to coordinate resources with the Perception orchestrator, which serves as the resource bridge AGENTS.md describes. The orchestrator reported that Perception holds under 3 GiB of the roughly 24 GiB in use, mostly one `still_there.py` job expected to end at about 20:25 IST. It undertook to message this project when that job ends and to hold new heavy local Perception jobs for about ten minutes. Invocation timing follows that notice. From the freeze onward, the investigator takes no other off-log memory readings to decide when to invoke. Every orchestrator notice used for timing is preserved verbatim in the result record. The orchestrator opened one window at 19:59 IST (9.69 GiB free, its reading). The investigator declined it because the second-round repairs were not yet frozen and asked for a later window. The alternative is remote MEDIA compute through a written grant, and it remains the next route if this instance closes. Other applications are left alone, and no resource entitlement is inferred.

## Disposition

Allow exactly **one additional fresh readiness window** for the unchanged engineering preflight, at the fixed output `D:/ic-data/mapped-cpu-preflight-v1-attempt2`. Run it only with `D:/ic-data/venv/Scripts/python.exe -B pilot/reference/launch_mapped_cpu_v1_resource.py D:/ic-data/mapped-cpu-preflight-v1-attempt2`. The original wrapper and the original adjudicator are prohibited for any output in this instance. The window uses the same readiness helper, child, loader, inputs and guards:

- 61 samples over at least 30 seconds, every sample at least 6.0 GiB free;
- final checked age at most 15 seconds before spawn;
- clean, unchanged source and commit at spawn;
- one child, with a 120-second external cap and 0.2-second monitoring;
- private and peak working set each below 2.5 GiB, and system free at least 4 GiB.

The wrapper refuses any other output name. It always uses the canonical attempt2 path in the child command. It also refuses if any `mapped-cpu-preflight-v1-attempt*-headroom.json` other than attempt1's exists in `D:/ic-data`. The resource adjudicator refuses if any `mapped-cpu-preflight-v1-attempt*` entry exists in `D:/ic-data` other than attempt1's two withheld files and attempt2's own records. It also reports that inventory.

**Spot precondition.** The window starts only after one spot reading of at least **7.0 GiB**, taken by the wrapper immediately before the window. The reading uses the same measurement function as the readiness helper (`ResourceGuard.measure`, Windows `GlobalMemoryStatusEx`). The 1.0 GiB margin is a heuristic to avoid wasting the window, not a predictor. It exceeds every within-window spread seen in the three earlier windows (0.318-0.433 GiB) and every drop from first sample to minimum (0.022-0.291 GiB), but those are three windows from one hour.

Every spot reading, passing or not, is appended and flushed to `D:/ic-data/mapped-cpu-preflight-v1-attempt2-spots.jsonl` before any decision. A spot below 7.0 GiB writes no reserved file and consumes no window. A passing spot consumes the window even if the window is later interrupted. Before the window starts, it writes two records: its log line and an exclusively created reservation file, `…-attempt2-reservation.json`, which is in the reserved list. The wrapper refuses to run again while either record exists. This guarantee depends on preserving those files. Deleting both by hand would re-open the instance undetectably, so they must never be deleted or edited.

Spot readings are capped at **eight**, must be at least **five minutes apart**, and must be measured before **2 December 2026 00:00 IST**, using the reading's own timestamp. Exhausting that schedule closes this instance, as a withholding does. The receipt records the spot log's SHA256 at window start. The adjudicator judges every earlier line against the fixed 7.0 GiB floor, requires every line to carry the run's commit, and requires every line to be measured after 30 November 19:30 IST.

The wrapper takes no lock. The investigator runs it only in the foreground, one invocation at a time, and preserves every invocation's console output, including exit-79 spot withholdings, in the result record.

Cumulative maxima for this engineering instance are two readiness windows, **one child and three engineering forwards**.

## Outcomes

If the new window withholds, or the spot schedule is exhausted, preserve the zero-output record and close the mapped preflight v1. This shared machine then did not sustain 6 GiB during the sampled windows. The next step is reassessment (remote compute through the MEDIA grant workflow, or independent design work), not another local window.

If the child is incomplete, times out or trips a guard, preserve it and close this mapped instance without a semantic or engineering-parity claim. A complete child is judged only by the mandatory combined audit, using `pilot/reference/adjudicate_mapped_cpu_v1_resource.py --audit D:/ic-data/mapped-cpu-preflight-v1-attempt2 --manifest-sha256 EXTERNAL_DIGEST`. That adjudicator overrides the analysis guide's reference to the original adjudicator for attempt2. It additionally requires:

- the named output;
- an unchanged spot log, with exactly one passing spot, which is the last line;
- a matching reservation;
- a passing spot no more than 60 seconds before the window starts;
- compliance with spacing, deadline, floor and commit;
- no other mapped attempt records.

The receipt binds this file's bytes, so run the audit before any edit to this disposition and record the outcome in a separate result record. A fresh independent outcome review follows.

Any timing or resource-guard result carries the spot precondition. Trimmed model pages may stay in standby cache when memory is plentiful, so throughput measured after a 7.0 GiB spot may be faster than at a 6.0-6.5 GiB launch. Likewise, the child's minimum system-free reading may sit higher than at a 6.0-6.5 GiB launch. Any later scientific execution amendment must therefore apply the same 7.0 GiB spot gate before its own readiness window, or measure throughput again at its own floor. A full parity/resource/planning pass permits only consideration of that separately specified amendment, with a readiness floor no lower than the base formula gives.

## Software and review

`pilot/reference/launch_mapped_cpu_v1_resource.py` copies the reviewed wrapper and adds the following:

- the fixed, canonical output name;
- the single-window check, with an exclusive reservation file;
- an exact frozen-status-line check on both protocol files, matching the line itself rather than a phrase quoted anywhere;
- the spot gate with its log, cap, spacing and deadline;
- the spot-log digest in the receipt;
- binding of this supplement and both resource scripts alongside every original source digest.

`pilot/reference/adjudicate_mapped_cpu_v1_resource.py` runs the unchanged reviewed adjudicator with the resource wrapper's source set and child command, then applies the attempt2, spot-log, reservation and sibling checks. Importing it rebinds the reviewed adjudicator's wrapper in-process, so the two adjudicators must never be imported into one process. Both files live outside `pilot/mapped/`, so the original wrapper's bound source set, the child's manifest bindings and every original file stay byte-identical.

Mocked controls:

- **Launch, 23 cases:** the original eight, plus spot, named-output, interrupted-window, deleted-log and deleted-reservation re-runs, other-window, cap, spacing, deadline, exact-status and a deliberately broken floor.
- **Adjudication, 32 cases:** the original twelve, plus original-wrapper sources, named output, spot log digest, single passing spot, spacing, timing, fixed floor, commit, earliest date, reservation, sibling attempts and malformed evidence.
- **Original checks:** the 33 original mapped launch, adjudication, readiness and guard checks still pass.
- **Mutation:** with the pre-review lenient spot check swapped in, six of the new adjudication cases fail.

Both [criticism rounds](reviews/mapped-cpu-resource-v1.md) were run by fresh Claude fallback reviewers, because the owner's default Codex reviewer was out of credit until 22:30 IST. Round 1's validity-critical findings were reproduced before repair. Round 2 found no validity-critical defect reachable without hand-tampering or a prohibited script. Its moderate findings were repaired with new controls or disclosed above. This freeze is investigator authority within the owner brief, not independent review approval.
