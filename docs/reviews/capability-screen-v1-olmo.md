# Review: capability screen v1-olmo execution addendum and port

## Round 1

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer. Snapshot: `e80bb7b` (the review checkout was `762255f`, whose only differences are a plan update and a line-ending rule). The pinned interpreter was unavailable in its sandbox, so the review was static. It compared the derived files line by line against v1, read the transformers 4.57.6 OLMo 3 modeling code and checked RunPod's pricing page. It wrote no files.

### Prompt

```
You are an independent reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit e80bb7b (clean). Context: a frozen capability screen (docs/capability-screen-v1.md) ran on Qwen2.5-1.5B-Instruct; its result is docs/results/capability-screen-v1-qwen15/README.md, and its frozen decision table sends the project to "a costed screen on a larger checkpoint (OLMo 3 7B first)". The costed proposal is docs/larger-checkpoint-screen-proposal-v1.md. Renting the GPU is the owner's decision and has not been made.

Under review (draft, not frozen):
- docs/capability-screen-v1-olmo.md, an execution addendum that claims to run v1 unchanged on allenai/Olmo-3-7B-Instruct on one rented CUDA GPU;
- pilot/screen_olmo/: olmo_profile.py, model_path_olmo.py, vectors_olmo.py, run_screen_olmo.py, pod_guard.py, launch_pod.py, setup_pod.sh, requirements-pod.txt, and the software controls check_screen_olmo.py (36 controls) and check_launch_pod.py (20 mocked controls). The investigator reports that both pass in D:/ic-data/venv-olmo3 (Python 3.12.10, torch 2.6.0+cpu, transformers 4.57.6). You may not be able to run that interpreter; review statically if so, and say so.

The ported files were derived from v1's pilot/screen/model_path.py, vectors.py and run_screen_v1.py. Compare them line by line (e.g. with git diff --no-index) and judge whether every difference is justified. The OLMo tokenizer and config files at the pinned revision are in D:/ic-data/olmo3-7b-instruct-tokenizer. The transformers 4.57.6 OLMo 3 modeling code is at D:/ic-data/venv-olmo3/Lib/site-packages/transformers/models/olmo3/modeling_olmo3.py.

Questions:
1. Is the addendum truly execution-only? Does anything change the science of v1, including its material, gates, thresholds, ledger, scoring, controls or decision rules, beyond what it declares? Are the new decision rows for the 7B outcome sound, fixed before output, and free of a route to rescue a failure?
2. Hook semantics on OLMo 3. OLMo applies its norms after attention and after the MLP. Is "block output L = input to block L+1" still the right residual-stream quantity, captured and edited by a forward pre-hook on layers[L+1]? Are gate-3's layer choices (block outputs 0 and 2 of 32) and its scale rule (set-0 median token norm) transferable without change? Do the controls in check_screen_olmo.py actually establish what the addendum claims?
3. Numerics and determinism on CUDA. Under BF16, eager attention, deterministic algorithms and CUBLAS_WORKSPACE_CONFIG, will the v1 bitwise sham and repeat controls hold? Is any v1 rule likely to be computationally invalidated on GPU for reasons unrelated to the model?
4. The guard, launcher, setup script and audit. Do they bound paid time and preserve evidence? Check the attempt-2 policy, the exit record, the console binding, the captured manifest digest, the weights-absent off-pod audit, the pinned file digests and the git-bundle delivery. Is anything missing that would make a paid run uninterpretable or unauditable?
5. The tokenizer and template. The default OLMo system message mentions function calling. Reusing the v1 material, which is screen-only and exposed only through Qwen outputs: is either a validity problem for this screen?
6. Cost and authority. Is the $10 cap with a 2-hour session limit realistic, and is the owner-authority boundary respected throughout?

Report: a verdict line (ready to freeze after listed repairs / not ready); findings ranked by severity, each with file and line and a concrete failure scenario; and anything you could not check, with the reason.
```

### Response (verbatim)

**Verdict: not ready.** The intervention port is faithful, but checkpoint loading, off-pod auditing, retry evidence and paid-session enforcement need repairs before freezing.

I reviewed the three derived files line by line against v1. The supplied checkout is actually clean `762255f`, whose differences from `e80bb7b` are a plan update and an added shell-file line-ending rule. All artifacts under review match `e80bb7b`. I changed no files.

1. **Blocker — the downloaded checkpoint cannot be loaded as specified.**  
   [olmo_profile.py:14](/D:/introspective-correlates/pilot/screen_olmo/olmo_profile.py:14), [setup_pod.sh:24](/D:/introspective-correlates/pilot/screen_olmo/setup_pod.sh:24), [run_screen_olmo.py:210](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:210).

   The nine-file allowlist includes three weight shards but omits `model.safetensors.index.json`. Transformers 4.57.6’s local loader checks for `model.safetensors` or its index; it does not discover these numbered shards automatically. The supplied `modeling_utils.py`, lines 935–986, establishes this directly.

   **Failure scenario:** setup downloads and successfully hashes all nine files, then the paid child fails at `from_pretrained` before its first call. The tiny controls miss this because their fixture saves an unsharded `model.safetensors`.

   **Repair:** download and pin the index, validate its shard references, distinguish weight-related files from tokenizer-only audit requirements, and add a tiny **sharded** checkpoint loading control.

2. **High — the promised Windows re-audit fails on source line endings.**  
   [run_screen_olmo.py:296](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:296), [capability-screen-v1-olmo.md:71](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:71).

   The audit requires byte-identical live sources, archived sources and pod digests. This checkout has `core.autocrlf=true`; I directly checked that `plan.py`, `score.py`, the OLMo runner and the base protocol contain CRLF, while their committed blobs differ. A normal Linux bundle checkout produces LF.

   **Failure scenario:** a scientifically valid pod run is copied intact to Windows, but audit rejects “changed live or archived source/input” despite both repositories having the same commit. The current shell-only `.gitattributes` addition does not fix Python or Markdown files.

   **Repair:** specify a canonical audit checkout with verified bytes, or audit against verified committed blobs and archived source bytes. Preserve exact evidence hashes; do not silently normalize retained artifacts. Git-bundle delivery itself is suitable, but commit identity alone does not establish working-file byte identity across platforms.

3. **High — external adjudication and attempt-1 evidence preservation have regressed from frozen v1.**  
   [launch_pod.py:64](/D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:64), [launch_pod.py:118](/D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:118), [run_screen_olmo.py:269](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:269).

   Attempt 2 checks only the first record’s exit/timeout flag, commit, sources and console hash. It does **not** validate the complete terminal record, reaping, command, attempt identity, resource-stop cause, partial output or model/environment continuity. Nonzero exits always receive `captured_manifest_sha256=None`; the initial manifest and partial files are therefore unbound.

   Separately, the raw audit never reads the external exit record or console. It cannot establish that its manifest matches the launcher’s captured digest, that the child exited normally, or that scoring fits within the external lifetime. Frozen v1 explicitly included those checks.

   **Failure scenarios:** deleting attempt-1 partial outputs still permits attempt 2; or an adverse exit record accompanies an internally consistent completed directory that passes the child audit. The twenty launcher controls do not test these cases.

   **Repair:** add mandatory combined adjudication, run it before permitting attempt 2, and retain digest-bound partial outputs for every spawned attempt. Validate success, incompletion, console capture, external timing and both attempts together. Keep both attempts during transfer rather than copying only the successful directory.

4. **High — child limits do not bound the paid session.**  
   [setup_pod.sh:15](/D:/introspective-correlates/pilot/screen_olmo/setup_pod.sh:15), [launch_pod.py:106](/D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:106), [capability-screen-v1-olmo.md:58](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:58).

   Setup, downloads, audits and transfer have no overall deadline. The launcher bounds each child independently and never terminates the rented pod. Two full 3,660-second backstops already total **7,320 seconds**, exceeding the **7,200-second session limit** before setup or evidence export.

   **Failure scenario:** attempt 1 times out after an hour, attempt 2 receives another full hour, and the pod remains billable afterward. The guard cannot enforce the stated spending boundary.

   **Repair:** specify the orchestrator/provider mechanism that enforces the rental-start deadline, record the actual price and ancillary charges, reserve export time, and refuse or shorten attempt 2 according to remaining session time. Preserve an incomplete result when that budget expires.

5. **Medium — the executable decision contradicts the new 7B table.**  
   [run_screen_olmo.py:140](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:140), [score.py:258](/D:/introspective-correlates/pilot/screen/score.py:258), [capability-screen-v1-olmo.md:46](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:46).

   Reusing `score.decide` unchanged means a semantic gate-1 failure still emits `prepare_costed_larger_checkpoint_screen_for_owner`; passing gates 1 and 2 emits `build_next_instrument_on_1p5b`. These conflict with the addendum’s reassessment and 7B actions. The audit blesses those incorrect actions because it recomputes the same function.

   **Failure scenario:** a 7B failure produces a machine-readable recommendation to escalate, although the prospective addendum requires reassessment first.

   **Repair:** retain the gate scorers but add a tested OLMo disposition adapter. Make the table exhaustive, including failure after the one format redesign and computational repair paths. State explicitly that inherited repair/redesign rules grant no additional paid execution authority.

   The **written new rows are otherwise sound**: they precede OLMo output, preserve the gate-1 precedence, and require fresh material for the single wording redesign. They offer no discretionary rerun of a scientific failure.

6. **Medium — exact cross-machine reconstruction is less controlled than in v1.**  
   [run_screen_olmo.py:227](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:227), [run_screen_olmo.py:289](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:289), [run_screen_olmo.py:351](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:351).

   The port removes v1’s four-thread setting from both execution and audit. Logits are copied to CPU, where FP64 reductions occur; reconstructed derived values must subsequently match JSON exactly.

   **Failure scenario:** pod and laptop use different CPU thread counts or reduction implementations, producing last-bit differences in log probabilities and rejecting valid retained BF16 outputs. I could not reproduce this numerically here, so this is a concrete portability risk rather than a measured failure.

   **Repair:** restore and record CPU reduction settings and verify a Linux-to-Windows reconstruction fixture before relying on it. Any tolerance for reconstructed FP64 quantities must be prospectively specified and justified; keep raw sham/repeat equality unchanged.

7. **Medium — guard exit classification is race-dependent and does not preserve the cause.**  
   [pod_guard.py:60](/D:/introspective-correlates/pilot/screen_olmo/pod_guard.py:60), [pod_guard.py:70](/D:/introspective-correlates/pilot/screen_olmo/pod_guard.py:70), [run_screen_olmo.py:175](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:175).

   The synchronous check raises an uncaught `RuntimeError`, ordinarily yielding exit 1. The watcher converts any `RuntimeError` into exit 75 without writing its cause or final measurements.

   **Failure scenarios:** a genuine memory-floor crossing detected synchronously is classified as a crash and loses its permitted resource retry; conversely, a CUDA measurement error detected by the watcher receives the resource-retry code without evidence that a resource threshold was crossed.

   **Repair:** distinguish measured threshold breaches from measurement faults, persist the reason and measurements before termination, and give synchronous and watcher paths consistent classifications. Test both paths.

The remaining scientific and numerical judgments are as follows.

**The hook quantity is correct.** In the supplied OLMo implementation, each block computes approximately

`u = h + norm_attention(attention(h))`  
`h_next = u + norm_mlp(mlp(u))`.

The norms act on branch outputs before residual addition. The decoder passes `h_next` positionally into the next block. Consequently, the pre-hook on `layers[L+1]` captures and edits exactly block output L. The final model norm also precedes the retained `lm_head` projection. The dimension changes and vector-width changes are justified; I found no hidden alteration to intervention arithmetic, material, ledger order, thresholds, coverage, scoring or statistical procedures.

Blocks **0 and 2** and the **set-0 median token norm** are transferable as a fixed operational recipe. They do not establish equivalent functional depths or equivalent perturbation effects across architectures. Relative norm scaling controls perturbation magnitude, not semantic equivalence. That limitation is acceptable for this exploratory anchor because its miss cannot independently trigger checkpoint escalation.

The 36 controls provide useful CPU architecture and artifact-path evidence. Their post-hook reference is particularly appropriate. They establish neither checkpoint loading from the actual sharded download nor CUDA behavior: [check_screen_olmo.py:69](/D:/introspective-correlates/pilot/screen_olmo/check_screen_olmo.py:69) explicitly uses CPU, and its census uses fixture evidence with no real resource measurements.

**CUDA sham and repeat exactness are plausible, not established.** Eager attention, evaluation mode, deterministic algorithms and the cuBLAS workspace setting are sensible. I found no specific operation that makes the unchanged within-run equality rules inherently invalid on the intended GPUs. Equality between a full-sequence vocabulary projection and a single-position projection is a different comparison and is not required by v1.

Nevertheless, the CPU controls cannot promise CUDA equality. PyTorch explicitly limits reproducibility guarantees across platforms and releases. Freeze a bounded, engineering-only CUDA control step and its failure disposition before scientific execution; never relax sham/repeat rules after seeing model results. [PyTorch 2.6 reproducibility documentation](https://docs.pytorch.org/docs/2.6/notes/randomness.html).

**The tokenizer template and material reuse are acceptable for this screen.** All six locally available pinned small-file digests match the profile. The native system message explicitly says no functions are available; mentioning function calling does not itself invalidate forced-choice screening. It does make the result conditional on this native template. Reusing Qwen-exposed, screen-only material is also acceptable without treating it as fresh confirmation material or subsequently admitting it to main-study calibration/confirmation. Neither exposure nor a cross-model difference isolates model size as the cause.

**The $10 request is realistic as a spending envelope, but the timing argument is overstated.** RunPod’s primary pricing page currently lists A40 at **$0.59/hour**, RTX 4090 at **$0.89/hour**, and L40S at **$1.09/hour**—approximately **$1.18–2.18 for two compute hours**, before ancillary charges. A booking quote still needs verification. [RunPod pricing](https://www.runpod.io/pricing).

Reading weights once supplies a bandwidth lower bound, not the claimed upper bound on forward time; parameter-count scaling likewise supplies no pessimistic runtime bound. Revise [the proposal’s estimate](/D:/introspective-correlates/docs/larger-checkpoint-screen-proposal-v1.md:41) accordingly. Two hours is plausible for a successful session, but cannot guarantee two maximal attempts plus setup and export.

The documents respect owner authority: they do not claim rental approval, and later stages require separate decisions. The scripts depend on the orchestrator enforcing that boundary; freezing software must remain distinct from authorizing rental.

I could not rerun either reported control suite. The specified interpreter failed immediately with `No Python at ...PythonSoftwareFoundation.Python.3.12...`; thus **36/36 and 20/20 remain investigator-reported counts**. I also could not test CUDA, real weight loading, throughput, provider termination or an actual cross-platform artifact transfer. The pinned Hugging Face endpoints were inaccessible through the browser tool, so I did not independently verify the shard LFS identities. These limits do not affect the directly established missing-index, source-byte, decision-output and external-adjudication findings.

### Investigator answers (revision 2, `5d13fe3`)

All findings are accepted.

1. **Blocker, shard index.** Fixed.
   - `model.safetensors.index.json` is pinned (SHA-256 `47a82668…`) and downloaded by setup.
   - Loading requires that the index reference exactly the three pinned shards.
   - Weight files (index and shards) are separated from tokenizer and config files.
   - New controls: a tiny checkpoint saved in shards loads identically with its index and fails without it, and the pinned index references exactly the pinned shards.
2. **Line endings.** Fixed by a canonical audit checkout.
   - Audits of real runs require the live checkout to be at the recorded commit, with working-file bytes equal to the committed blobs (`canonical_checkout`).
   - Off the pod, the audit runs from a `git clone -c core.autocrlf=false`.
   - Retained artefacts are never normalised.
   - New controls: this CRLF checkout is rejected, and an LF clone is accepted.
   - The investigator also found that the frozen v1 material digest `338754f0…` is the CRLF working-file digest. The committed blob is `5987f400…` as LF bytes, unchanged since the freeze. The addendum now states the material's identity by its committed blob.
3. **External adjudication and attempt-1 evidence.** Fixed.
   - Every exit record now carries a fixed set of fields, the manifest present at exit, the digest of the full output inventory, and any guard stop records.
   - `adjudicate_pod.py` validates each record against its console, output and fixed child command. It requires attempt 1 to be a resource-only stop (guard 75 with a recorded resource cause, or the backstop) with retained partial output before any attempt 2, and the launcher calls it before spawning attempt 2.
   - For the final attempt it checks: exit 0 without timeout; the captured manifest equals the retained manifest and the console's report; scoring time fits inside the external lifetime; the child's raw audit passes; the sibling inventory is exact.
   - Controls cover deleted partial output, an edited console, crashes, guard faults, a bare exit 75, and changed sources or commit.
4. **Paid-session bound.** Fixed with the orchestrator, which holds the pod with a 2-hour fuse and a $10 ceiling and ends it at "done" or the fuse.
   - The launcher requires the fuse's UTC time and reserves 900 s for export.
   - It starts an attempt only if at least 1,800 s remain, and shortens the backstop to the remaining time.
   - Attempt 2 runs only if it fits. Otherwise the incomplete attempt 1 is the result.
   - The actual price and charges are to be recorded from the orchestrator's notices.
5. **Decision output.** Fixed.
   - `decide_olmo.py` keeps v1's dispositions and maps them to the 7B table, which is now exhaustive. It covers a CUDA-preflight failure, incompletion, invalidity, both gate-1 failure kinds, a gate-2 failure, a pass, and failure after a redesign.
   - Every follow-up that needs paid execution is a request to the owner.
   - All rows are tested.
6. **Cross-machine reconstruction.** Fixed.
   - CPU reductions are pinned to 4 threads during execution and audit, and in the child's environment.
   - The investigator measured the risk directly: the same retained Qwen BF16 logits gave different FP64 last bits for 136 of 200 calls between 1 and 4 threads.
   - The pod audit stays exact. The off-pod audit allows FP64 derived quantities to differ by at most 1e-9 nats (BF16 resolution is about 1e-2), while raw tensors, counts, answers and dispositions must match exactly. This tolerance is specified before any OLMo output and was tested.
7. **Guard classification.** Fixed.
   - A measured breach is a `ResourceLimit`: it writes `resource-stop.json` with its reason and measurements, and exits 75.
   - A measurement failure is a `GuardFault`: it writes `guard-fault.json` and exits 70, with no retry.
   - The synchronous check and the watcher classify identically, and both paths are tested.

**Numerics on CUDA.** Accepted as "plausible, not established". An engineering-only CUDA preflight (`cuda_preflight.py`) now runs on the pod before the census. It uses a neutral sentence that is not screen material. It checks bitwise repeat equality, zero-delta sham equality at block outputs 0 and 2, and that an injection changes the logits, and it times 20 forwards. Its failure disposition is fixed: no census, an engineering result, and the session ends.

**Cost text.** Accepted. The proposal no longer calls parameter scaling or weight bandwidth an upper bound. It uses RunPod's Secure Cloud prices (A40 $0.59, RTX 4090 $0.89, L40S $1.09 per hour; about $1.20–2.20 for two hours) and names the fuse as the spending bound.

**Not checkable by the reviewer.** The control counts are investigator-run (now 71 and 37). CUDA behaviour, real weight loading and throughput remain untested until the pod's preflight.


## Round 2: focused repair check

1 December 2026. Same reviewer (Codex CLI). Diff `e80bb7b..5d13fe3`, at clean `717a151`. Static review: the pinned interpreter was unavailable. No files written.

### Prompt

```
You are the same independent reviewer, doing a focused repair check. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 717a151 (clean). Your round-1 review of the OLMo execution addendum and port, and the investigator's answers, are in docs/reviews/capability-screen-v1-olmo.md. Revision 2 is commit 5d13fe3. Diff it against e80bb7b to see the repairs (git diff e80bb7b 5d13fe3).

Check each of your seven findings, plus the CUDA-numerics and cost points:
- is it repaired, partially repaired or not repaired?
- did any repair introduce a new defect?

Look especially at:
- pilot/screen_olmo/adjudicate_pod.py and launch_pod.py: attempt policy, record fields, inventory binding, session deadline, sibling inventory, and the interaction with the CUDA-preflight record's name;
- run_screen_olmo.py: canonical_checkout, the off-pod tolerance function `close` and where it applies, threads, and guard handling in run();
- pod_guard.py: classification and exit codes;
- decide_olmo.py and the addendum's decision table;
- cuda_preflight.py: does it use no screen material, and is its disposition fixed?
- whether the 1e-9 nat off-pod tolerance is justified and correctly confined.

The pinned interpreter may be unavailable in your sandbox; review statically if so, and say so. Report: a verdict line (freeze / do not freeze), each finding's repair status with file and line, any new defect with a concrete failure scenario, and anything you could not check.
```

### Response (verbatim)

**Verdict: do not freeze.** Findings 1, 2 and 5 are repaired. Findings 3, 4, 6 and 7 are partially repaired; the remaining gaps concern evidence validation, deadline handling and numerical scope.

I reviewed `git diff e80bb7b 5d13fe3` at clean checkout `717a151`. The reviewed implementation matches revision 2; the subsequent difference adds the review record. I changed no files.

1. **Finding 1 — checkpoint loading: repaired.**  
   [olmo_profile.py:21](/D:/introspective-correlates/pilot/screen_olmo/olmo_profile.py:21), [run_screen_olmo.py:183](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:183), [check_screen_olmo.py:222](/D:/introspective-correlates/pilot/screen_olmo/check_screen_olmo.py:222).

   The index is pinned and downloaded, its references must equal the three pinned shards, and weights are correctly separated from tokenizer-only audit requirements. The added controls exercise loading a genuinely sharded checkpoint with and without its index. I independently hashed the available index: it matches `47a8266860f2a5f95c021fb4d7d3a469a95ee8b445742becbb6b19632cfc6e95`. No new defect found in this repair.

2. **Finding 2 — Windows source bytes: repaired.**  
   [run_screen_olmo.py:282](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:282), [run_screen_olmo.py:339](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:339), [addendum:96](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:96).

   Real-run audits require the recorded commit and working-file bytes equal to its blobs, followed by equality with the archived sources. The prescribed `core.autocrlf=false` checkout addresses the original failure without modifying retained evidence. No new defect found.

3. **Finding 3 — external adjudication and retry evidence: partially repaired.**  
   [adjudicate_pod.py:33](/D:/introspective-correlates/pilot/screen_olmo/adjudicate_pod.py:33), [adjudicate_pod.py:58](/D:/introspective-correlates/pilot/screen_olmo/adjudicate_pod.py:58), [adjudicate_pod.py:71](/D:/introspective-correlates/pilot/screen_olmo/adjudicate_pod.py:71).

   The repair now binds partial output inventories and consoles, checks reaping, validates attempt 1 before retry, and combines terminal evidence with the raw audit. These are substantial improvements.

   **Remaining defects:** field presence is stronger than field validation. In particular:

   - `stop_records` is never compared with the retained stop files, and the alleged resource measurements are not validated against the named threshold.
   - The final external commit/source identities are not joined to the final manifest’s corresponding identities.
   - Environment continuity, launcher identity and session chronology are recorded but not validated. The command check also leaves the interpreter and `-B` unchecked.

   **Concrete failure test:** alter only an exit record’s `stop_records` to claim `gpu_memory_floor`, retaining a digest-bound `guard-fault.json` in the output inventory. With exit 75 and `timed_out=false`, `validate_attempt1` accepts the claimed resource classification because it examines the duplicated record dictionary rather than reconciling it with the retained files. That permits a retry without coherent evidence of a resource-only stop.

   **Sibling inventory is repaired correctly.** [adjudicate_pod.py:95](/D:/introspective-correlates/pilot/screen_olmo/adjudicate_pod.py:95) checks the attempt prefix, while the prescribed [preflight filename at addendum:87](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:87), `olmo7b-cuda-preflight.json`, lies outside that prefix. The documented procedure does **not** introduce a sibling-name collision.

4. **Finding 4 — paid-session bound: partially repaired.**  
   [launch_pod.py:122](/D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:122), [launch_pod.py:131](/D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:131), [addendum:74](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:74).

   A shared fuse, 900-second export reserve, minimum remaining time and shortened backstop replace the two-independent-hours policy. The addendum assigns actual pod termination to the orchestrator.

   **New defect:** the launcher calculates remaining time **before** collecting the environment. That collection can make two sequential subprocess calls, each with a 60-second timeout.

   **Failure scenario:** with 2,701 seconds until the fuse, the launcher grants an approximately 1,801-second child timeout. Environment collection then consumes 120 seconds. The child can consequently finish with only about 780 seconds reserved for export. Recalculate immediately before spawning. The adjudicator also needs to validate the recorded timestamps and deadline relationship; currently it merely returns the deadline string.

   Actual enforcement of the provider/orchestrator fuse remains an operational prerequisite I could not verify.

5. **Finding 5 — executable decision table: repaired for this screen.**  
   [decide_olmo.py:19](/D:/introspective-correlates/pilot/screen_olmo/decide_olmo.py:19), [run_screen_olmo.py:137](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:137), [addendum:62](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:62).

   The adapter preserves v1 dispositions and precedence while emitting the specified 7B actions. The written table closes repeated invalidity/redesign failures and makes further paid execution owner-gated.

   The investigator’s statement that every table row is executable and tested is too broad: the adapter has no prior-redesign state, and CUDA failure/incompletion are handled outside it. That does not invalidate the mapping for this initial screen; any later separately authorized protocol must enforce its remaining allowance.

6. **Finding 6 — cross-machine reconstruction: partially repaired.**  
   [run_screen_olmo.py:235](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:235), [run_screen_olmo.py:331](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:331), [run_screen_olmo.py:296](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:296), [run_screen_olmo.py:396](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:396).

   Four threads are restored. The default on-pod audit remains exact, and raw sham/repeat equality is unchanged.

   **New defect: tolerance is not correctly confined.** `close` tolerates every floating-point leaf in both derived metrics and the entire scientific summary. That includes probability mass, permutation probabilities, bootstrap percentages and hidden-state norm scales—not solely quantities measured in nats.

   **Concrete failure test:** a gate-3 permutation probability changed by `5e-10` passes this comparison, although it comes from deterministic integer counts and has no CPU log-normalization justification.

   The reported **136/200 differing reductions** establishes a portability concern, but supplies neither their maximum difference nor a Linux-to-Windows result. BF16 resolution is not an error bound for FP64 reconstruction. Thus **1e-9 nats is plausible but insufficiently justified quantitatively**. Record the observed deviations, restrict tolerance by field and units, and retain exact comparison for deterministic statistics. Concept-vector reconstruction also remains bitwise exact; cross-platform success there is still unverified.

7. **Finding 7 — guard classification: partially repaired.**  
   [pod_guard.py:111](/D:/introspective-correlates/pilot/screen_olmo/pod_guard.py:111), [pod_guard.py:135](/D:/introspective-correlates/pilot/screen_olmo/pod_guard.py:135), [run_screen_olmo.py:238](/D:/introspective-correlates/pilot/screen_olmo/run_screen_olmo.py:238).

   Once the output directory exists and execution enters the `try`, measured breaches correctly produce 75 and measurement faults 70, with distinct records.

   **Remaining integration defect:** `start_guard()` performs its initial check outside that handler. Its watcher also starts before `record_dir` is assigned.

   **Failure scenarios:** an initial host-memory breach raises uncaught `ResourceLimit` and exits 1; the same breach detected during tokenizer preflight or checkpoint hashing can exit 75 without a stop record. Both lose the promised classification/evidence, and the latter is rejected as a bare 75 when requesting attempt 2. Establish the record destination and common exception handling before the first check.

8. **CUDA-numerics point: repaired prospectively; behavior unverified.**  
   [cuda_preflight.py:47](/D:/introspective-correlates/pilot/screen_olmo/cuda_preflight.py:47), [cuda_preflight.py:75](/D:/introspective-correlates/pilot/screen_olmo/cuda_preflight.py:75), [addendum:62](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:62).

   Its forwards use only the fixed neutral sentence, not screen material. Importing the runner does not itself load the material. Repeat, both shams and injection effects are checked; failure disposition is fixed before output.

   Execution remains procedural: the launcher neither requires nor binds a passing preflight record. Exceptions before result writing also leave no preflight JSON. These limitations should be addressed or explicitly assigned to the supervising procedure.

9. **Cost point: text repaired; operational verification pending.**  
   [proposal:41](/D:/introspective-correlates/docs/larger-checkpoint-screen-proposal-v1.md:41), [addendum:74](/D:/introspective-correlates/docs/capability-screen-v1-olmo.md:74).

   Parameter scaling is no longer called an upper bound, and weight bandwidth is correctly described as a lower bound. Retry must fit the same session. Booking price, ancillary charges and actual termination remain to be verified at execution.

The pinned interpreter failed with `No Python at ...PythonSoftwareFoundation.Python.3.12...`; this was a **static repair check**. I did not rerun the reported 71 or 37 controls, test CUDA or full checkpoint loading, reproduce the reduction measurements, perform a cross-platform transfer, or verify the rental fuse. The concrete failure scenarios above follow from the inspected control flow; they are not claimed as executed reproductions.

### Investigator answers (revision 3)

All points are accepted.

- **3. Evidence validation.**
  - Stop records must now equal the retained stop files.
  - A claimed resource stop must show measurements that cross its named threshold, and any guard fault excludes a retry.
  - The final manifest's commit and sources must equal the launcher's record.
  - The launcher identity must be the bound source.
  - The command must be the fixed child command, including the interpreter name and `-B`.
  - The child environment must be the fixed one, and the chronology must fit the session deadline.
  - Between attempts, the commit, sources, launcher, deadline, interpreter, model directory, GPU, package digest and Python are checked for continuity.
  - Your concrete scenario, a record claiming `gpu_memory_floor` beside a retained `guard-fault.json`, is now a control and is refused. So are a resource claim whose measurements don't cross the threshold, a bare 75, and a guard fault exiting 75.
- **4. Deadline.** Remaining time is recomputed immediately before spawning, after the environment has been recorded. A control advances the clock by 120 s during environment collection and confirms that the launch is refused. The adjudicator validates the start time plus the backstop against the deadline minus the reserve, the end time against the deadline, and the wall time against the elapsed time.
- **5. Scope of the decision mapping.** Wording corrected. `decide_olmo` produces the post-run rows. The launcher and adjudicator enforce the CUDA-preflight and incompletion rows. Failure after a redesign belongs to a later protocol, which must enforce its own allowance.
- **6. Tolerance.**
  - Now confined by field to the CPU log-sum-exp quantities and those derived from them. Permutation p-values, bootstrap bounds, scales and everything else are exact. Your 5e-10 permutation-p scenario is a control and is rejected.
  - The justification is now quantitative. On all 936 retained Qwen logit calls, 1, 2, 3 and 8 threads against 4 differ by at most 7.2e-15, with no answer changed. The worst-case summation bound for 100,278 terms is about 1.1e-11.
  - Concept vectors and scales showed no thread variation. Off the pod they must lie within 1e-12, absolute and relative respectively, and the audit then replays with the pod's retained values, so hook and delta checks stay bitwise exact.
  - The fixture passes the off-pod audit. Linux-to-Windows reconstruction stays untested until first use, and a failure there is an audit-portability fault that leaves the pod's exact audit standing.
- **7. Guard integration.** `run_screen_olmo.guarded` creates the output directory, sets the record destination and installs the single handler before the first measurement. The watcher starts only after that. Controls cover a breach on the first check, a measurement fault on the first check, and a breach during the body.
- **8. CUDA preflight.** The launcher now refuses to start without a passing preflight record and binds its digest; the adjudicator checks it again. The preflight writes its record even when it raises.
- **9. Cost.** Operational verification (booking price, charges, fuse) is recorded from the orchestrator's notices at execution.

Controls now pass 96 (port) and 55 (launcher and adjudicator), run by the investigator.

## Round 3: last focused check

1 December 2026. Same reviewer. Diff `717a151..fb71647`, at clean `fb71647`. Static: the pinned interpreter was unavailable. No files written.

### Prompt

```
You are the same independent reviewer, doing a last focused check before a freeze. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit fb71647 (clean). The record of your two earlier rounds and the investigator's answers is docs/reviews/capability-screen-v1-olmo.md. Revision 3 is fb71647; diff it against 717a151 (git diff 717a151 fb71647).

Check only:
(a) whether each partially repaired item from your round 2 (findings 3, 4, 6 and 7, and the CUDA-preflight binding) is now repaired;
(b) whether the revision-3 changes introduce any defect that would invalidate a paid run, or make it unauditable or misclassified.

The relevant files are pilot/screen_olmo/adjudicate_pod.py, launch_pod.py, run_screen_olmo.py (guarded, close, adopt_retained, audit), pod_guard.py, cuda_preflight.py, the two check_* files and the addendum docs/capability-screen-v1-olmo.md.

Rank anything you find as blocker, major or minor, with file, line and a concrete scenario. Do not re-raise items you already accepted as repaired unless revision 3 broke them. The pinned interpreter may be unavailable; review statically if so, and say so. End with a verdict line: freeze, or do not freeze.
```

### Response (verbatim)

Revision 3 repairs the deadline, numerical-scope and initial-guard defects. Finding 3 remains partially repaired: two retry paths can still consume paid execution without satisfying the stated policy.

I reviewed clean `fb7164760d347c608cadb318b2a379f1e51ea67a` against `717a151`, including the earlier review and answers. I changed no files. The pinned interpreter still fails with `No Python at ...PythonSoftwareFoundation.Python.3.12...`; this check was static.

1. **Major — the timeout alternative bypasses the guard-fault exclusion.**  
   [adjudicate_pod.py:109](D:/introspective-correlates/pilot/screen_olmo/adjudicate_pod.py:109)

   `validate_attempt1` accepts `timed_out is True` independently of the retained stop records. Consequently, a record containing a digest-bound `guard-fault.json` still authorizes attempt 2 if marked timed out. The new guard-fault exclusion applies only to the exit-75 alternative.

   **Concrete scenario:** a measurement fault is recorded near the external deadline, but the backstop kills the child before termination completes. The launcher records both the fault and `timed_out=true`; retry is accepted despite evidence of a measurement fault. Separately, changing a crash record’s timeout flag is not rejected by a check that elapsed time reached the backstop.

   Reject retained guard faults before either retry alternative, and require timeout evidence consistent with the recorded backstop. The controls cover fault exits and timeouts separately, but miss their conjunction.

2. **Major — continuity is checked after the paid retry, rather than before launch.**  
   [launch_pod.py:135](D:/introspective-correlates/pilot/screen_olmo/launch_pod.py:135), [adjudicate_pod.py:136](D:/introspective-correlates/pilot/screen_olmo/adjudicate_pod.py:136)

   Before attempt 2, the launcher checks attempt-1 evidence and current commit/source identities. It then collects the proposed environment and spawns without comparing the interpreter, model directory, packages, GPU or session deadline with attempt 1. `continuity` performs those comparisons only during final adjudication.

   **Concrete scenario:** after a genuine resource stop, attempt 2 is invoked with the same pinned weights at a different directory—or from another Python environment. It consumes the remaining paid attempt and can complete successfully, but mandatory adjudication rejects it for changed model directory or interpreter.

   Compare the proposed second-attempt identity with the retained first record before creating the console or spawning. Keep the final comparison too. The added environment-change control establishes retrospective rejection, not prevention.

3. **Minor — preflight exception recording remains incomplete.**  
   [cuda_preflight.py:79](D:/introspective-correlates/pilot/screen_olmo/cuda_preflight.py:79)

   Torch/Transformers imports, deterministic setup and runner import remain outside the new `try`.

   **Concrete scenario:** a broken pod installation raises while importing Transformers. No preflight JSON is written, contrary to the investigator’s statement that raised preflight failures leave a record. Census launch correctly remains blocked, so this is an engineering-evidence gap rather than scientific misclassification. Extend failure recording to initialization.

Repair status:

| Round-2 item | Status |
|---|---|
| **3 — external evidence/retry** | **Partial.** Stop-file reconciliation, threshold checks and final-manifest identity joins are repaired; findings above remain. |
| **4 — deadline** | **Repaired.** Remaining time is recomputed after environment collection; chronology is checked against the deadline. Actual fuse enforcement remains an execution prerequisite. |
| **6 — reconstruction** | **Repaired statically.** Tolerance is field-confined; permutation statistics, bootstrap bounds and decisions remain exact. Retained vector/scale adoption is bounded before replay. Cross-platform behavior remains unverified and explicitly disclosed. |
| **7 — guard integration** | **Repaired.** Output destination and common handler precede the first measurement and watcher startup. |
| **CUDA-preflight binding** | **Repaired**, with the minor recording limitation above. Launch requires a passing engineering record and adjudication verifies its captured digest. |

I found no additional validity-critical defect in `close`, `adopt_retained`, or their audit integration. I did not execute the reported 96/55 controls, CUDA checks or cross-platform reconstruction.

**Verdict: do not freeze.**

### Investigator answers (revision 4)

All points are accepted.

1. **Timeout and guard fault together.** `validate_attempt1` now rejects any retained `guard-fault.json` before considering either retry route. The backstop route additionally requires a non-zero exit and an elapsed time within 5 s of the recorded backstop. New controls:
   - a guard fault that is then killed by the backstop is refused;
   - a crash record relabelled as timed out is refused;
   - a genuine backstop stop is accepted.
2. **Continuity before the paid retry.** Before creating the console or spawning, the launcher now compares the proposed attempt 2 with attempt 1's retained record on commit, sources, launcher, deadline, preflight, interpreter, model directory, GPU, package digest and Python. New controls show that a changed model directory, interpreter or deadline is prevented with nothing launched. The final adjudication keeps its own comparison.
3. **Preflight initialisation.** All imports, the deterministic setup, the hashing, the loading and the checks now run inside the recorded section. A control with an import failure confirms that a record is written (`passes: false`, the error, `engineering_only: true`) and that the exit code is 3.

Controls: 96 (port) and 65 (launcher and adjudicator), run by the investigator.

**Freeze decision.** These repairs are narrow and each has a control. Following the bounded-review practice used for v1, the addendum freezes on them without a fourth reading.

**Unresolved limitation at freeze.** Revision 4 is verified only by the investigator's software controls. CUDA behaviour, real weight loading, provider fuse enforcement and Linux-to-Windows reconstruction remain untested until execution, and each has a fixed disposition in the addendum.

