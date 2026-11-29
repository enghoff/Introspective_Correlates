# Native v2: two bounded development reviews

29 November 2026. Read-only source criticism before model scoring, not independent approval. No sealed confirmation material is in scope. The main causal-introspection study remains gated. Exact historical v1 code, failed attempt and reproduction remain preserved separately.

## Round 1: new material and numerical primitive

Reviewer: fresh `/root/native64_design_review`, no inherited conversation. Prompt supplied AGENTS.md; frozen native v1; v2 proposal; preregistered normalization fault; fresh v2 data; `native64.py`; primitive fixture. Requested expected-direction validity, lexical/punctuation/valency alternatives, arithmetic/causal-position/input faults, concrete failure tests, actual source hashes and commands. Explicitly prohibited edits, model inference and network access. This was a single bounded round on exposed development/numerical-control material.

Reviewed identities (SHA256, actual file bytes):

```text
AGENTS.md 01f0ea3da74d9d5b3a777917fb5765ec7c939e2f03ba0a664bece104a96068cc
docs/native-syntax-benchmark-v1.md ef8b92633aa2531808980e20e85a070752792e3978280ecdd46af3587ddfa72c
docs/native-syntax-benchmark-v2-proposal.md 2af3acb92db2b456c3b4177e5b780b173f3b74b02eae259bf36fa0ca10960390
docs/reviews/native-normalization-fault-v1.md 838ef4ebc95b6d087ad1576c33b0ca2b34bbc0e398bd87e8157edccdde32aaf8
pilot/syntax/native-data-v2-draft.json 7000c05b8b6f079118d7ca74eb22ccbbcc856afb2daa0664f864b97d644e3894
pilot/syntax/native64.py 92fb9dcbca8631dfed757ed700c4599d78e64fa5ea410cdccdcc5388399337d1
pilot/tests/native64_fixture.py 946bd3aaa58a71d3c2d2b4b714d2e4ff72bfb207a994d87c30e58d9b3397d5ec
retained raw.safetensors 0ebb473f8e32d30a65e6fcdf166d172f22e0a801837df4f2236d2d12f8b53ce0
```

Executed `D:/ic-data/venv/Scripts/python.exe pilot/tests/native64_fixture.py D:/ic-data/native-normalization-fault-v1/raw.safetensors`, exit 0. Reviewer independently observed FP32 residual 3.91130035473e-5 nats versus the 1e-5-nat limit; corrected FP64 residual 7.32747196253e-15 nats, independent Python residual 7.1054273576e-15 nats. One numerical control, no semantic result or chance baseline. It found no demonstrated arithmetic/causal-position defect in the primitive.

Prioritized findings and investigator answers:

1. Governing verbs, `that`, valency and punctuation remain confounded with the expected direction. Retain the narrow continuation claim. A later causal design needs separately authored crossed cues and transfer; influencing this proxy alone cannot establish syntax, revision or introspection.
2. Comma-free NPZ rows invite repair/naturalness effects. Keep both non-GP variants mandatory; report their differences explicitly. Failure does not show absent syntactic competence.
3. “Ambiguous” is a construction label, not balanced or validated ground truth, especially packed/pruned. They remain descriptive with no correctness or eligibility role. Do not tune them from output.
4. Primitive profile guards can reject unexpected shape/dtype before returning the tensor. Retention is explicitly limited to successfully returned one-dimensional BF16 projections; save each immediately, before size/normalization/metric checks. Available tensors survive subsequent failure. No promise of recoverability after failed raw IO or a pre-return model/profile exception.
5. Actual runner/reducer were not reviewed in round 1. Build a versioned implementation and exercise actual tokenizer binding, all 32 calls, raw/normalized reconstruction and coherent-substitution limits before round 2 and freezing. Investigator controls passed: thirteen reducer inconsistencies; twenty-six artifact inconsistencies; normalization/metric/vector-write failures each retained the available raw tensor. Round 2 separately inspects the actual implementation.
6. Unseeded random test head and missing profile/input edge cases weakened reproducibility. Replaced its weights with fixed values; added empty/singleton, negative-infinity, invalid token IDs and unexpected head dtype/rank controls. No model output was read to choose these changes.

The reviewer considered the unchanged gates defensible prospective operational development criteria, without a population/aggregate-chance interpretation. Eight sets in two reused categories cannot demonstrate confirmation generalization; 5% pair mass permits 95% elsewhere. FP64 normalization does not upgrade the underlying BF16 model/projection.

## Round 2: actual runner, reducer and artifact controls

Requested fresh `/root/native64_runner_review` with no inherited conversation. Prompt supplied the actual v2 primitive, runner, reducer, both fixtures, new data, proposal and normalization record. Requested runnable validity-critical faults in source/input identity, raw reconstruction, normalization, frozen decisions, failure retention, guards and provenance. Explicitly prohibited edits/model inference/network; permitted three named model-free commands. Disclosed thirteen reducer and twenty-six artifact inconsistency controls and three failure-retention controls as investigator results to challenge independently. Review response and disposition pending; do not call this approval.
