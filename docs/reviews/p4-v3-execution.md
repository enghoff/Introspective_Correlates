# Independent v3 execution review

Fresh reviewer `/root/v3_runner_review` inspected the uncommitted execution code on 29 November 2026 before model inference. They inspected the execution protocol, runner, ledger and model-free fixture for decision parity, truth isolation and launch conditions. Both the CLI and synthetic ledger checks ran without weights.

The reviewer confirmed the scoring gate and evaluator-only metadata. The proposed launcher needed a fresh Windows reading of at least 6 GiB, a same-device live GPU baseline below 1 GiB, the shared lock check, and hard limits of eight minutes, 4.75 GiB and four CPU equivalents. The runner also needed an explicit CUDA profile check and a guard sample after loading weights before the anchor forwards. A supplied GPU baseline alone was insufficient to verify the live shared condition.

The launcher checks Windows memory immediately before SSH and checks WSL memory, shared lock and GPU use again in the detached job. The runner records the launcher readings, verifies the CUDA build and visible RTX 3070, and checks resources after CUDA initialization and again after loading. A complete synthetic ledger passes its positive, null and broken controls. The exact rendered truth audit is separate. [Execution protocol](../p4-instrument-v3-execution.md) and [truth audit](p4-v3-rendered-truth.md).

The follow-up check added validation of the cgroup peak-memory interface before loading, resource samples after each anchor forward, and audit verification of the recorded Python fingerprints. The same-text cross-phase calls test repeatability through the shared phase-independent scorer. They do not establish that both phases encode a sense equally well.
