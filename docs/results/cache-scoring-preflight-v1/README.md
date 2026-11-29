# Existing-model cache-scoring engineering result

29 November 2026. All **12/12 continuation-token scores** and **2/2 continuation sums** had **0-nat cached/full differences**, against prospective <=1e-4-nat tolerance. Both raw cache-copy repeats were exact. These are deterministic engineering comparisons with no chance baseline or sampling uncertainty; no semantic, history-intervention or introspection qualification follows.

The [fixed preflight](../../cache-scoring-preflight-v1.md) completed all eight canonical forwards at clean `86ce00c`, using existing pinned Qwen1.5B CPU BF16. Launch exit 0, 13.406 seconds against 60 seconds, no timeout/reaped. Scoring work 2.656 seconds. Sampled peak private 4,036,685,824bytes/working 3,464,445,952bytes and minimum free 5,704,572,928bytes remained within the 6-GiB/4-GiB guards. Sampling does not prove absence of every transient excursion.

Wrong-position controls differed by 19.6112047678 and 19.6476672282 nats versus >0.001 required. FP64 normalization residuals 5.2402526762e-14/4.1855408028e-14 nats versus <=1e-10 allowed. First target tokens were included from final prefix positions 4/6; remaining cached scores use the continuation's predecessor logits. No probability normalization/causal-index fault was found.

The [fresh independent raw review](../../reviews/cache-scoring-preflight-v1.md) reconstructed scores with independent stable summation (maximum stored-score difference 5.06e-14 nats) and direct Torch operations, verified tokenizer/offset/provenance identities, and found both aligned full-vocabulary raw matrices exactly equal. It found no invalidating discrepancy for this narrow engineering result.

Preservation limit: only pre-branch original-cache tensors were saved. Post-branch preservation is an in-process key/value equality check, without retained post-cache tensors/metadata or explicit layer-count equality. It cannot be independently reconstructed from saved cache data. The source flow/eight raw-logit files are not an independent runtime call trace. Reused launcher exceptional-capture limitations remain; actual success/console/terminal evidence was verified.

Retained small [manifest](manifest.json), [summary](summary.json), [events](events.jsonl) and [terminal record](exit.json). Raw tensors, exact source/protocol/input snapshots and console remain outside git at `D:/ic-data/cache-scoring-preflight-v1` and adjacent `.log`/`-exit.json`. Original manifest SHA256 `99970842d7f48029e52f54ef8f120a0151b6d82400cac5b11131ca73128f201a` was captured independently by the launcher and verified against all 19 listed files.

Stop this preflight; no general equivalence, changed-cache validity, longer-context sensitivity, donor alignment or main-study gate is established. Next develop the finite [history-dependent sequence-preference specification](../../history-priming-v1.md), retaining all previously failed routes.
