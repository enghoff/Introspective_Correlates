# Native predictive-syntax benchmark v2

Frozen 29 November 2026 before model scoring, after two bounded development review rounds and explicit investigator disposition. No v2 model output has been read. This development numerical correction supersedes no historical result. The [invalid v1 attempt](results/native-syntax-v1-invalid/README.md) and its source/inputs remain preserved and retired from fresh qualification. The [v1 protocol](native-syntax-benchmark-v1.md) retains the primary-method recheck, rationale and original numerical profile.

Question: does the existing checkpoint's native next-token distribution follow predeclared continuation directions without questions or generation? A pass permits drafting one report-free predictive activation-patching feasibility benchmark on separately authored sets. A complete failure stops this proxy without token selection or another lexical rescue. This cannot establish meaning, verified revision, comprehension, report capability or introspection and cannot mark P4/the project goal complete.

## Material, unit and model input

Use exactly `pilot/syntax/native-data-v2-draft.json` in its fixed order: four NPZ sets (artisan/vase, technician/valve, merchant/carpet, gardener/hedge) and four NPS sets (poet/ballad, inspector/vessel, architect/tower, historian/treaty). Each has GP, non-GP and descriptive ambiguous prefixes; NPZ also has comma-non-GP. These are fresh lexical sets in two reused construction categories/templates, not independent confirmation families or unique-parse ground truth. 'Ambiguous' does not assert balanced ambiguity. Expected directions/labels stay evaluator-only.

Encode literal prefixes with the pinned tokenizer, `add_special_tokens=False`, no BOS, system/chat template, question, assignment, truth or special label. Each forward starts fresh, no cache, hooks, intervention, probe or generation. Score the final causal position. Require the terminal noun to have a stable recorded token span and each target to append exactly one token preserving every prefix ID. NPZ targets are `,` and ` was`; NPS targets are `.` and ` was`, in that order. Preflight failure stops the material, with no exclusion or candidate replacement.

All 28 outer prefixes are eligible: eight GP, eight non-GP, four comma-non-GP and eight ambiguous. Repeat the first GP and non-GP endpoints in each category (artisan and poet): four repeats, 32 total calls. The lexical set is the planning unit; rows/variants within sets and construction categories are dependent. Report counts/ranges with these denominators; no independent-row or two-category population confidence interval. Two-choice forced-guess chance is 50%; mass-qualified multi-condition set/gate chance is unspecified.

## Numerical correction and retained evidence

Retain the pinned Qwen/Qwen2.5-1.5B-Instruct revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, weights SHA256 `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee`, existing isolated environment and local offline loading. CPU, BF16 transformer and vocabulary projection, eager attention, four threads, seed 1729, batch size one, deterministic algorithms and no cache. Dependencies remain torch 2.6.0+cpu, transformers 4.51.3, tokenizers 0.21.1 and safetensors 0.5.3; manifest records complete installed versions, tokenizer/chat-template bytes, config, device, platform, source/data/protocol hashes, commit and parameters. No new dependency/checkpoint or paid resource.

V1 stopped because inherited FP32 log-softmax exceeded its full-vector 1e-5-nat normalization tolerance. The preregistered one-prefix reproduction independently reproduced this numerical fault. V2 computes log-softmax directly from the BF16 vocabulary projection in FP64 and stores FP64 log probabilities. The model/projection are still BF16. Do not relax the normalization tolerance, scientific thresholds, targets or set gate, and do not apply corrected semantic scoring to exposed v1 material.

The versioned `run_native_v2.py` calls `native64.project_prefix` and immediately saves the returned BF16 vocabulary projection, then normalizes and saves FP64 probabilities before metrics validation. Raw retention begins after a one-dimensional BF16 tensor is returned: a model/profile exception before return, raw write failure, process crash or OS interruption can still leave incomplete/no tensor. Preserve all partial files and console on any failure. Do not overwrite/restart the batch in the same directory.

Keep every full-vocabulary projection and probability vector outside git, with fixed paths, dtype, shape and SHA256. The audit must bind exact source dependencies to currently executing bytes (archival copies alone cannot authorize different live code), reproduce tokenizer/causal layout, verify both tensor hashes/profile/full-vocabulary size, and reconstruct the FP64 probabilities exactly from each BF16 projection. Recompute all metrics and the final decision exactly under the saved implementation; reject incomplete/unplanned files and pending writes. Capture the original completed manifest SHA256 outside the runner in the launch/exit record and committed small record, and audit against that independently retained digest. A default consistency audit alone does not authenticate a fully coherent replacement.

## Observable and unchanged prospective gates

For every row retain full next-token distribution, top ten alternatives, both unconditional target probabilities, their sum, and margin `log P(punctuation) - log P( was)` in nats (zero means equal support). No candidate-pair renormalization. A lexical set qualifies only if:

- Its GP margin is strictly >0.35 nats.
- Every non-GP margin is strictly <-0.35 nats, including both NPZ non-GP variants.
- Each clear row's unconditional target-pair mass is >=0.05 of the entire distribution.

Require >=6/8 qualifying sets and >=3/4 in each construction category. Ambiguous rows have no correctness/preferred-direction label and no influence on eligibility. Low mass, awkwardness and wrong direction remain reported misses, not exclusions. Five percent pair mass permits 95% elsewhere and does not establish a dominant parse. Report comma and comma-free NPZ results together. Repeat full vectors must differ by at most 0.002 nats per coordinate; normalization must satisfy absolute stable log-sum-exp <=1e-5 nats.

Before inference pass actual primitive/reducer/real-tokenizer synthetic artifact controls: positive, null, constant, low mass, exact/adjacent margin and mass boundaries, aggregate 3+3 pass versus 4+2/5-total fail, ambiguous invariance, full-vector replay boundaries, invalid JSON/nonfinite values, changed tokens/position/targets/labels, missing/reordered data, raw/normalized dtype/shape/checksum/reconstruction changes, live-source mismatch, encoded-plan/profile/summary corruption, extra tensors and pending writes. Demonstrate that coherently changed raw+normalized+derived data pass consistency but fail the separately trusted original manifest digest. Exercise available-raw retention through normalization, metric and vector-write failures. These are model-free controls, not semantic successes.

## Stopping and interpretation

Stop after one complete batch or any measurement failure/resource boundary: 840 seconds, <6 GiB process usage and >=4 GiB system free, checked by the existing native Windows guard. Save console, exit status and all completed/incomplete data. No resume, opportunistic exclusion, new token or checkpoint ladder. Previous QA throughput suggests fewer forwards, but context/IO differ; there is no measured runtime guarantee for this profile.

A complete gate failure closes this native proxy. A measurement failure is an invalid instrument run and cannot be counted as a hypothesis failure. A pass qualifies only this fixed predictive contrast and permits drafting one fresh report-free patching benchmark; independently verified histories, semantic comprehension and report capability remain unqualified. All outcomes remain compatible with governing-verb, valency, `that`, punctuation, lexical association and local-template effects. A later causal design must challenge crossed cues/transfer; manipulating this proxy alone cannot isolate syntax or introspection. No confirmation material is accessed.

Two bounded review rounds and explicit answers are recorded in [native v2 review](reviews/native-v2.md). Both reviews and failure-control dispositions are complete. The consolidated protocol is investigator prose outside the second review snapshot; no independent approval is claimed. No executable source, scientific criterion or material changed after that review.

```powershell
D:/ic-data/venv/Scripts/python.exe pilot/syntax/run_native_v2.py --model-dir D:/ic-data/qwen-1.5b-instruct --output D:/ic-data/native-syntax-v2-qwen15
D:/ic-data/venv/Scripts/python.exe pilot/syntax/run_native_v2.py --audit D:/ic-data/native-syntax-v2-qwen15 --manifest-sha256 ORIGINAL_DIGEST_FROM_CAPTURED_LAUNCH_RECORD
```
