# Read-only mapped CPU loading: finite engineering preflight v1

30 November 2026. Prospective draft; no installed-model run authorized by this document yet. The [referent/payload launch was withheld](results/referent-payload-v1-withheld/README.md), with zero scientific forwards. Preserve its frozen protocol and failed readiness window. This is an execution-engineering checkpoint, not a third scientific redesign or a retry of that study.

## Question and decision

Can the same installed Qwen1.5B BF16 CPU computation use read-only file-backed weights and owned-process page trimming, preserve known raw outputs, and fit measured local RAM/time budgets? If this single preflight passes, consider one separately specified execution-policy amendment for the unchanged scientific study. If it fails, preserve its reason and close this memory-loading instance; no automatic retry, trim-frequency tuning, quantization, GPU stack or new checkpoint follows. No study example, fitted readout, intervention assignment, report or confirmation material is read.

Hardware inspection found Intel Arc130V graphics, 33,873,780,736 bytes physical RAM, no NVIDIA utility, and CPU-only installed PyTorch. The old RTX3070/grant records are historical, not inherited hardware. Do not alter other applications. Keep the existing Python3.12.10/torch2.6.0+cpu/transformers4.51.3 environment and pinned model assets; no package installation, new weight or spending.

## Method and limits

Primary documentation read30November: [PyTorch memory-backed tensors](https://docs.pytorch.org/docs/stable/generated/torch.from_file.html), [meta construction/assign loading](https://docs.pytorch.org/tutorials/recipes/recipes/module_load_state_dict_tips.html), [Microsoft working sets](https://learn.microsoft.com/en-us/windows/win32/memory/working-set) and [EmptyWorkingSet](https://learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-emptyworkingset). Current web docs are newer than the pinned runtime; actual installed APIs and software parity must be exercised rather than assuming newer behavior. No external implementation code is imported.

Construct Qwen2 on the meta device. Parse the pinned safetensors header, reject malformed/overlapping/wrong-size/non-BF16 entries, and expose tensor views through a Python read-only mmap and PyTorch buffer views. Assign existing BF16 values without a resident full-model copy. Reconstruct the nonpersistent rotary buffer on CPU from the same installed class/config, restore tied embedding/head identity, require every parameter on CPU/BF16 and backed by the expected mapped storage. No training, mutation, conversion, interpolation or numerical layer replacement. The source file is opened read-only; keep its mapping alive for the reader's entire lifetime. PyTorch's nonwritable-buffer warning must be recorded and explained, not mistaken for permission to write through it. Inference must never write a parameter.

Call Windows EmptyWorkingSet on **GetCurrentProcess only**, once after construction and after each of the28decoder blocks and the LM head. This removes resident pages from this child process; it does not change their values or other processes' settings. Pages may need soft/hard faults later, so performance is unknown. Record successful trim counts/timing and retained raw equality. Native peak working set remains a lifetime peak; trimming does not erase that recorded maximum or relax the system-free guard.

First qualify with a tiny deterministic Qwen2 software fixture having28blocks, small hidden/vocabulary widths, same tied-head/rotary structure and BF16. Compare normal and mapped loading at lengths10/29, including real block14replacement and block24capture, both suffix branches and repeats. Known positive is exact parameter/buffer/logit/feature parity; null is no-op replacement; broken rotary, header/offset/shape/source and trim failures must be exposed. Tiny random-model software behavior supplies no semantic evidence. Preserve faults before fixes. Obtain a fresh bounded engineering/source critique before any installed-model preflight; this is separate from the completed two-round scientific instrument checkpoint.

## Fixed installed-model ledger and criteria

Exactly three uncached batch-one forwards, CPU BF16/eager/four threads/seed1729/deterministic algorithms, no chat/BOS/sampling, no hidden warmup:

1. The ten IDs from case0 of the closed cache-engineering artifact: `[785,3054,374,11340,13,362,3241,374,1787,13]` (ordinary room/window text). Compare the **entire10x151936BF16logit matrix** exactly with its retained `0-full.safetensors`, not just selected tokens.
2. Repeat that ten-ID list cyclically and truncate to29IDs. Retain full logits and final-position block14/block24vectors; no semantic targets or task labels.
3. Repeat call2 exactly; require complete retained raw equality.

The historical baseline manifest is `D:/ic-data/cache-scoring-preflight-v1/manifest.json`, trusted digest `99970842d7f48029e52f54ef8f120a0151b6d82400cac5b11131ca73128f201a`; case0full raw SHA256 `76c5e468ea2490f66b8b6d35737e7fdab650f80298e85326fd982b65cd4f9d9c`, encoded-input SHA256 `46e795a58170a5fc440a13c807c4bbe45708ddbfffd4c6b41a948c18a9a6be6b`. Verify source assets/revision and these retained identities before use. This reuses a nonscientific numerical reference, without reopening the stopped cache-validity study or making a changed-cache claim.

Pass requires exact baseline/repeat parity, finite retained tensors, all29post-module trim hooks exactly once per call (plus one construction trim), correct CPU buffer/parameter/storage identity, unchanged source-file digest, completed3/3calls and all resource guards. Report raw discrepancy magnitudes even after failure. No selected successful position/subset or relaxed numerical tolerance.

Before committing to a future788-call study, require the planning estimate `setup_seconds + 788*(max(call2_seconds,call3_seconds)+0.10) + 60 <= 1500` seconds, leaving300seconds inside the existing1800-second external cap. This conservative comparator is not a statistical throughput bound; the eventual study's external timeout still governs. If parity passes but this estimate fails, close this proposed execution path for the frozen budget.

## Resource and retention policy

At most one fresh61-sample/>=30-second readiness window with every sample >=6.0GiB free and final pre-spawn age<=15seconds. This lower-memory **engineering** profile has a distinct window and no study-call authority. One child, external/native120-second cap, .2-second monitoring, private/peak-working each<2.5GiB and system-free>=4GiB. Failed readiness withholds; guard/timeout/crash preserves an incomplete preflight, without retry. No lower floor or extra attempt follows an exposed failure.

Reserve64MiB raw/artifact storage. Save each returned full logit matrix/hidden observations before validation, source/config/header identities, hook traces, raw trim counts/timing, actual memory extrema, all input IDs, model/dependency/OS/device/precision/commit, exact source snapshots and terminal/log receipts. Capture an external manifest digest and audit retained values. No raw-retention promise before a forward returns or its save succeeds.

If successful, a later execution proposal may use a sustained readiness floor no lower than `max(6.0,ceil_to_quarter_GiB(4.0+max(observed_peak_working,observed_peak_private)/GiB+0.5))`; preserve the4-GiBfree/6-GiBprocess/1800-second scientific runtime guards and all scientific criteria. The preflight itself grants no amendment, readiness retry or study run. Record the concrete prospective disposition first. All scientific material remains unexposed.

Preparation update:27tiny random-model software controls pass, with one header-format fault reproduced/preserved before repair. The [software checkpoint](results/mapped-cpu-software-v1/README.md) records scope and exact identities. The installed-model preflight is not frozen/run and its runner remains a draft. Native free memory subsequently rose to9.65GiB; prioritize the unchanged already-reviewed scientific CPU path under its explicit resource-only disposition. The mapped loader is not used or qualified by that change. Official [buffer ownership](https://docs.pytorch.org/docs/2.15/generated/torch.frombuffer.html) and [safetensors layout](https://raw.githubusercontent.com/huggingface/safetensors/main/README.md) were additionally read; their API semantics were checked in the installed runtime, not inherited from newer web documentation.
