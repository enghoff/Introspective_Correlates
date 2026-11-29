# Cache-scoring preflight: independent raw-result critique

29 November 2026. Fresh `/root/cache_preflight_result_review`, actual measured clean `86ce00cc2365b5192014f6d0b210db3983309cc2`, read-only. Actual source/protocol/snapshots/inputs/logits/cache/manifest/events/summary/launcher records inspected without project imports, model loading, inference, network or edits. No semantic or intervention qualification and no approval.

## Exact prompt

```text
Fresh bounded read-only result/instrument critique under D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md. No edits/network/model inference/model loading/acquisition/external messages. Inspect AGENTS.md and docs/study-design.md as needed, protocol docs/cache-scoring-preflight-v1.md, actual source pilot/tests/check_cache_scoring.py and exact snapshots/raw tensors/encoded-inputs/manifest/events/summary at D:/ic-data/cache-scoring-preflight-v1, adjacent .log and -exit.json. Measured clean commit86ce00c; trusted captured original manifest SHA256 99970842d7f48029e52f54ef8f120a0151b6d82400cac5b11131ca73128f201a. Exactly8forwards2nonscientifictextsCPU BF16 existingpinnedQwen1.5; full-vs-cache selected targetlogprob andsum differences0nats each; rawidentitycache repeats exact; originalcache unchanged per sourcecheck; wrong causalposition max19.6112/19.6477nats; norms<5.25e-14; exit0 launch13.406s vs60 timeout, no timeout/reaped. Independently reconstruct scoring from actual raw tensors/IDs/offsets without project imports (torch/safetensors read permitted, no forward). Check model/source/protocol/input identity, causal positions especially firsttargettoken, scalar flags/negativecontrols and launcher evidence. Challenge unsupported equivalence/generalization, self-reported cacheimmutability, raw retention and guard/provenance limits. Return prioritized findings, exacthashes/commands, and what readiness follows; no semantic/P4/P5/historyintervention qualification or approval. Preserve measuredfiles; no newcontrols/inference. One bounded checkpoint. Files held stable while review runs.
```

## Reviewer response

The two fixed inputs pass the narrow engineering comparison: all 12 continuation-token scores have **0-nat cached/full differences**, and both complete continuation sums differ by **0 nats**, versus the prospective `1e-4`-nat limits. Exact cached-repeat logits match on both inputs. These deterministic comparisons have no chance baseline or sampling uncertainty; they establish readiness only for the measured cache-copy/scoring operation.

I inspected the actual artifacts without project imports, model loading, inference, network access or edits. Independent `math.fsum` normalization reconstructed the scores within `5.06e-14` nats of stored values. A separate direct Torch reconstruction reproduced stored scores and normalization residuals exactly.

Prioritized findings:

1. **Original-cache preservation is source-checked, not independently recoverable.** Only pre-branch cache tensors are retained. `cache_unchanged=true` comes from an in-process key/value equality check; there is no retained post-branch original cache to compare independently. That check also omits cache metadata and explicit original layer-count equality. This limits the wording of the preservation claim, without contradicting the observed canonical-copy result. A future instrument could retain post-branch tensors plus cache metadata and require exactly 28 key/value pairs; do not rerun this frozen batch merely to add that evidence.

2. **No general numerical-equivalence or intervention qualification follows.** There are two short nonscientific inputs, 12 scored continuation tokens, one checkpoint/profile and no donor transplant. Exact agreement cannot establish longer-context behavior, changed-cache validity, donor/recipient alignment, history persistence, scientific sensitivity or semantic/report validity.

3. **Resource and execution evidence support this completed launch, with ordinary provenance limits.** The terminal record reports exit 0, 13.406 seconds against 60 seconds, no timeout, and child reaped. Console and launcher hashes match. Source control flow contains exactly four forwards per input; eight returned-logit artifacts match that ledger. These are not an independent runtime call trace. Memory enforcement samples every 0.2 seconds; sampled minima/maxima cannot exclude every transient excursion. The launcher's exceptional terminal-capture limitation remains applicable.

The causal alignment is correct. Input 0 has five prefix and five continuation tokens; first target ID `362` uses full row `4` and `prefix[-1]`. Input 1 has seven prefix and seven continuation tokens; first target ID `1084` uses full row `6` and `prefix[-1]`. Remaining cached targets use `cached0[:-1]`. Exact tokenizer IDs, offsets, decoding and prefix stability reproduce from the retained tokenizer JSON. Both aligned full-vocabulary raw matrices are exactly equal, a stronger descriptive observation than selected-score agreement for these inputs.

The deliberately wrong causal alignment changes a target score by **19.6112047678** and **19.6476672282 nats**, respectively, versus `>0.001` required. Stored normalization residuals reproduce at **5.2402526762e-14** and **4.1855408028e-14 nats**, versus `1e-10` allowed. My independent stable-sum residuals are at most `1.78e-15` nats. All retained logit/cache tensors are finite BF16; each prefix cache contains 56 tensors of expected dimensions. Both events and summary agree.

Verified identities:

- Commit: `86ce00cc2365b5192014f6d0b210db3983309cc2`; clean tree observed.
- Original manifest: `99970842d7f48029e52f54ef8f120a0151b6d82400cac5b11131ca73128f201a`
- Protocol: `7c391af9c37deb6deebb288ef7d2092776548ee47f5a0eb1203e4df0e0416285`
- Preflight source: `4e6111e14fb5ededb0e32fd24978ea051febf75269f4c0b4d164cb3feccb34a1`
- Launcher: `44d7e581fc0a6bfd3a023f3e990a36a88a2e166502693634428f48bb408dd658`
- Console: `436dd0cfdb47d0bedbe6ad8e3f8ad38d7ca86e61b9a39523ff580293b503ba73`
- Weights: `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee`

Every manifest-listed file hash matches, with no unlisted measured files. Live source matches archived bytes. Three inherited files—`modeling.py`, `resources.py`, `run.py`—match Git after CRLF normalization; preflight, checkpoint loader, protocol and launcher match Git bytes exactly. Actual local model/config/tokenizer/license file hashes match the manifest; upstream revision attribution remains recorded provenance rather than independently retrieved upstream verification.

Reconstruction used `D:/ic-data/venv/Scripts/python.exe -` with standard-library JSON/hash/math/subprocess, `safetensors.torch.load_file`, `tokenizers.Tokenizer.from_file`, and Torch tensor operations only. For each selected raw row `z` and target `t`, the independent score was:

```python
m = max(z)
score = z[t] - (m + math.log(math.fsum(math.exp(x-m) for x in z)))
```

Rows reconstructed were `full[n-1:-1]`, `cat(prefix[-1:], cached0[:-1])`, and the broken control `full[n:]`, against targets `ids[n:]`. No measured files were changed.

This supports proceeding to **specification of a separately reviewed cache/history assay**. It supplies no semantic, P4/P5, history-intervention or introspection qualification, and this review is not approval of such claims.

## Investigator disposition

Accept all limitations; preserve the measured batch unchanged. Retain the source-checked immutability claim with its missing post-branch/metadata evidence, not a stronger external audit claim. No rerun to add that evidence. Investigator separately verified trusted manifest, all 19 listed file hashes and actual console/exit capture, and retained the small result record. Proceed to the scientific specification's grammar, nonadditive controls, dependent units and numerical audit; no donor intervention or main-gate waiver.
