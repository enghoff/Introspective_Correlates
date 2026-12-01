# Costed capability screen on OLMo 3 7B Instruct: proposal for owner decision

1 December 2026. **Status: proposal. Nothing is rented and no money has been spent.** Renting compute is the owner's decision. Approval must reach the Perception orchestrator from the owner directly.

## Why

The frozen [capability screen v1](capability-screen-v1.md) [ran on Qwen2.5-1.5B-Instruct](results/capability-screen-v1-qwen15/README.md):

- **Gate 1 (answering about clearly stated meanings)** failed semantically: 41 of 48 items correct against at least 43 required, and 12 of 16 referent items against at least 14.
- **Gate 2 (saying whether its own interpretation changed)** failed completely: 0 of 24 changed and 0 of 24 same histories correct. The model answered "cannot tell" every time, with no indication of hidden separation (post-hoc AUC 0.52).
- **Gate 3 (localization anchor)** qualified.

The frozen decision table says that for a gate-1 failure that is not format-limited, the next step is to "prepare a costed screen on a larger checkpoint (OLMo 3 7B first) with a whole-route envelope, for an owner decision". This document is that preparation.

## What would run

The same screen, with its material, gates, thresholds, decision table and ledger unchanged, would run on **`allenai/Olmo-3-7B-Instruct`**. The details of that model, checked 1 December 2026 from the Hugging Face API:

- revision `6e5971d9eba42665f5bd5a0fcf047f299ce1dccc`;
- Apache-2.0 licence, not gated;
- 7.30 billion BF16 parameters, about 14.6 GB of weights;
- 32 layers, hidden size 4096.

OLMo was chosen over other 7–8B models because its training data and intermediate checkpoints are open, which matters for later history and provenance questions.

Porting the screen to this model needs the following changes, each recorded in a protocol addendum (v1-olmo) and given a focused independent review before any rental:

1. **Model path.** Block-output hooks and final-norm logits for the `Olmo3ForCausalLM` architecture.
2. **Dependencies.** A separate environment with a transformers version that supports `olmo3` (the current pinned 4.51.3 does not), on Linux and CUDA.
3. **Tokenizer preflight.** The checks for single-token answer forms, stable digits after the gate-3 prefix, and spans are re-run with the OLMo tokenizer. If any material item fails, the rule for handling it is fixed before any output.
4. **Chat template.** OLMo's native template, with its default system message as shipped.
5. **Resource guard.** A Linux and CUDA memory guard replaces the Win32 guard. The wall-clock cap and the census-without-early-stop rules stay.
6. **Numerics.** BF16 on GPU, with deterministic algorithms where available. Exactness of shams and repeats is checked as in v1.

All of this, including a smoke test of the hooks on a tiny randomly initialised OLMo 3 configuration, can be done locally and for free. Only the 1,016-call census needs the rented GPU, and it would run a frozen job.

The laptop cannot host the 7B: the weights alone need about 15 GB of RAM, against the roughly 10 GiB it frees. MEDIA was ruled unsuitable by the orchestrator. A 4-bit quantised local run is rejected because it changes the internal states that later interventions would target.

## Cost

There is no measured 7B throughput. The only measurement is the v1 run itself: 1.42 s per call for the 1.5B on the laptop CPU, with a mean of 141 input tokens. Parameter-count scaling (7.30 / 1.54 ≈ 4.7) suggests about 6.7 s per call on that CPU, but it is not a bound, because memory traffic and kernels do not scale exactly with parameters.

On a 24 GB GPU, reading the 14.6 GB of weights once per forward sets a lower bound of roughly 15–30 ms per call. Eager attention, Python overhead and the hooks add an unknown amount. The pod's engineering-only CUDA preflight times 20 forwards before the census starts. The session's fuse, not this estimate, is what bounds the spend. The session time is likely dominated by starting the pod, installing the environment, downloading 14.6 GB of weights and running the verification.

Indicative prices (1 December 2026), to be checked when booking. The independent reviewer read RunPod's own pricing page: A40 $0.59/h, RTX 4090 $0.89/h and L40S $1.09/h on Secure Cloud, which the orchestrator will use. That is about $1.20–2.20 for two hours of compute, before small storage charges. Aggregator figures for Community Cloud are lower but are not used.

| GPU | Approximate price per hour |
|---|---|
| A40 48 GB, RunPod Secure Cloud | $0.59 |
| RTX 4090 24 GB, RunPod Secure Cloud | $0.89 |
| L40S 48 GB, RunPod Secure Cloud | $1.09 |
| A100 80 GB (only for a later 27–32B stage) | about $1.19–2.19 |

| Item | Estimate |
|---|---|
| **The screen itself**: one Secure Cloud session capped at 2 hours by the orchestrator's fuse, with a retry only if it fits inside that session | **about $1.20–2.20; cap $10, approved by the owner** |
| **Whole route on the 7B, if the screen passes:** instrument development, interventions, histories, reports, confirmation and replication. About 20–40 sessions of about 1 hour, plus a 50 GB persistent volume for 2–3 months, plus a ×3 allowance for failed attempts and review cycles | **about $50–150** |
| **Escalation to a 27–32B checkpoint** (Gemma 3 27B IT or OLMo 3.1 32B Instruct on 80 GB GPUs), only if the 7B also fails | **about $200–600 more**, as a separate owner decision |

These are order-of-magnitude figures. The first rented session measures the actual throughput, and the estimate for every later stage is revised from that measurement before any further request.

## Decision requested from the owner

1. Approve the 7B screen with a **$10 cap**, given to the orchestrator directly, or decline it.
2. Note the whole-route envelope of about $50–150. Each later stage still comes back as its own costed request.

If declined, the larger-checkpoint route stays closed, and the project reassesses on the 1.5B with the v1 result as the binding limit. The frozen table does not trigger the one-time gate-2 wording redesign after a gate-1 failure, so that would need a new reassessment rather than a rerun.

Sources for prices, retrieved 1 December 2026: [computeprices.com](https://computeprices.com/providers/runpod), [northflank.com](https://northflank.com/blog/runpod-gpu-pricing), [stacko.net](https://stacko.net/pricing/runpod-pricing), [usagepricing.com](https://www.usagepricing.com/blueprint/runpod). Model: [allenai/Olmo-3-7B-Instruct](https://huggingface.co/allenai/Olmo-3-7B-Instruct).
