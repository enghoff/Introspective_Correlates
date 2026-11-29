# Tiny Gemma2 arithmetic diagnostic completed

All **4/4 authored configuration checks** matched the preregistered expectations across exactly **8/8 no-cache forwards** at clean `8c096b4`. The input and weights are tiny/random, with no pretrained model/tokenizer/data. These deterministic arithmetic checks have no chance baseline or statistical interval; they establish no semantic/report capability or natural-model qualification.

| Precision/profile | Direct-head versus canonical, maximum unnormalized logit difference | Corrected-transform versus canonical |
|---|---:|---:|
| FP32, uncapped | 0 | exact equality |
| FP32, stress cap 0.25 | 0.02197141945362091 logit units | exact equality |
| BF16, uncapped | 0 | exact equality |
| BF16, stress cap 0.25 | 0.0224609375 logit units | exact equality |

The original-precision cap operation reproduced canonical logits in all four profiles; deliberately wrong causal position differed in each. FP64 normalization passed <=1e-12-nat absolute log-sum-exp; independent Python stable summation residual was zero nats on all four saved vectors. Retained raw canonical/projection tensors preceded prospective correction/validation. The stress cap 0.25 is deliberately artificial and is not the actual checkpoint setting or a bound on actual-model scoring error.

This reproduces why the old uncapped direct Qwen head operation cannot automatically score Gemma2. No production adapter was added and no pretrained qualification was inherited. Actual checkpoint config/weights, BOS/tokenizer/QA format, pretrained logits, memory loading and throughput remain untested. The [conditional case](../../natural-model-feasibility.md) still needs separate criticism and access/resource checks before a model experiment; the earlier closed routes remain closed.

The guarded child took 3.5 seconds, launcher wall time 4.0 seconds against 30 seconds, exit 0, no timeout/reaped. Sampled peak private usage 361,709,568 bytes and working set 281,989,120 bytes were below 6 GiB; minimum sampled free memory 13,472,759,808 bytes exceeded 4 GiB. These tiny-run statistics do not estimate pretrained-model memory or throughput.

Original captured manifest SHA256 `337bb161318df82b517bc80537e6c2a4bb0e486d8572cb80d86f51ba2238591c`. Raw/corrected vectors, exact diagnostic/protocol/dependency source copies, partial results and adjacent console/exit remain at `D:/ic-data/gemma2-scoring-diagnostic-v1`. The investigator's separate no-forward reconstruction checked that original digest, live source hashes, summary/tensor checksums, exact canonical/corrected equality and independent normalization. This was investigator verification, not independent review approval; launcher exception/provenance limits from the finite-control result also apply.
