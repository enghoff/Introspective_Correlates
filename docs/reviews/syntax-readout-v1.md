# Response-readout diagnostic review

29 November 2026. Development material only; no model output or sealed confirmation access. Two bounded independent read-only checkpoints are recorded separately from investigator checks. Criticism is not execution approval or qualification of comprehension.

## First checkpoint: protocol, truth and reducer

Reviewer `/root/readout_protocol_review`, fresh context, base `5581953d3a18f3538f17a0036d18a052286538d5`. Its initial turn failed before findings because the service reported a usage limit. A single retry after the stated time succeeded with direct local access. Do not count the failed attempt as review. The successful reviewer inspected repository rules, study design, the proposal, authored data and numerical reducer, plus `screen.py` and the discovered continuation scorer. It did not inspect `Reader.render`, runner, fixtures, tokenizer preflight or model outputs.

Question supplied: independently inspect the six-pair prospective protocol and actual unscored source for truth/factivity, independent units, evaluator/input separation, strict parsing, matched raw-choice versus historical threshold comparisons, decision boundaries, causal claims and concrete corruption tests. Read-only scope excluded model inference, edits, sealed material and external communication. The prompt disclosed both historical 0/12 syntax gates, stopped checkpoint escalation, reused construction templates and new actor fillers; it requested exact hashes, actual commands and limitations.

| Inspected source | SHA-256 |
| --- | --- |
| `pilot/syntax/readout.py` | `438143596a14179ea5bbb6cdba8098848a3e2b4b4b82e8f7e06edc2055e4b326` |
| `pilot/syntax/readout-data.json` | `a4e236157f5f2c7a58b5119028f68adc7b60776af873d0217dbaf4b67b202246` |
| Original proposal snapshot | `782ecde1b9e1bd9cdf5b99e2a80e8c0eb5a1122518064e7fdcd7b4de0f538075` |
| `pilot/syntax/screen.py` | `2f5a6b89d00609dd44532576c780e24d0c05a6e0cbca89a504893a92302b54e6` |
| `pilot/redesign/continuations.py` | `d1a24ce73fa9972ad5b5a744d5c686e7f16d62bbbb97b962c67e1e864c03bcb0` |

Actual commands: `Get-Content` for instructions/design/artifacts/dependencies; `git rev-parse HEAD`; `Get-FileHash -Algorithm SHA256`; dependency discovery with `Get-ChildItem pilot -Filter continuations.py -Recurse`; a heredoc to `python -B -` for pure scorer/parser controls. An initial `pilot/continuations.py` read used the wrong path; discovery located `pilot/redesign/continuations.py`. `rg` was unavailable. No files were edited and no model was loaded.

### Findings and requested failure tests

The reviewer found no truth-label error in the twelve passages and no mismatch between the decision table and route predicates. It explicitly checked factive NPS complements and passive MVRR agents. Six authored pairs are planning units, not six new ambiguity families; 48 question views cannot support independent-binomial precision. Strict parser failure is an interface outcome, not proof of absent semantics. A positive comparison establishes dependence on response procedure (sequence scoring, greedy continuation and formatting), not changed internal meaning, revision, causal access or introspection.

It reproduced a high-priority source-layer integrity fault: `validate_generation` accepts changed decoded `text` with unchanged generated token IDs, allowing a parsed actor to change from farmer to hunter. `raw_text` is likewise outside that pure numerical validator. The parent reported a separately implemented tokenizer-decoding check in the runner, but the reviewer explicitly did not inspect or validate it. Required tests: mutate `text`, `raw_text`, and both together, including inside nested repeats, while retaining token IDs; execution/audit must reject each.

Controls were specified appropriately but outside the inspected implementation. Requested: exact zero choices unresolved; candidate-order reversal; all-correct 12/12 endpoints and 6/6 pairs; a single wrong question invalidating endpoint/pair; constant actor/yes responses failing paired success; wrong causal positions, shared branch state, wrong argmax/tie order, early/invalid termination and missing EOS; EOS at token 12 versus cap without EOS; first-token discrepancy above 0.002 nats; gains confined to one category; a single exclusive likelihood loss; and failure of the secondary six-view margin gate.

The manual second truth ledger does not parse sentences. Its agreement with the prose is supported by this source reading and the frozen text hashes, not by a second hardcoded label array alone. Clarify that limit in the protocol.

### Investigator answers and evidence

Preserve the pure-validator reproduction explicitly: the investigator independently changed text from farmer to hunter while keeping tokens and invoked `validate_generation`, which accepted it and changed parsed actor 0 to 1. Do not represent the numerical function as a standalone full artifact audit. The production runner checks `text` and `raw_text` by decoding the saved token IDs with the pinned tokenizer before reduction, both at execution and reanalysis. The real-tokenizer synthetic artifact fixture exercises the actual measurement and audit functions, using normalized synthetic transition logits and no model weights. All thirteen rehashed corruptions were rejected, including the six requested outer/nested text mutations. Rehashing the corrupted events ensures rejection is not merely a stale checksum.

Expanded controls passed: all-positive and null outcomes; zero-choice handling; reversed candidate orders; one wrong generated question; constant actor/yes output; two gains in one versus two categories; one exclusive likelihood loss; exact 0.35-nat secondary threshold failure; wrong positions/prefix/top choice/tie order/first-token mismatch/termination/nonfinite metadata/replay drift; normalized-logit greedy tie, EOS, cap, token-12 EOS and fresh branches. A legitimate early EOS is retained as an unresolved empty answer, not deemed numerical corruption. Software nulls remain software controls, not behavioral model null evidence.

Tokenizer-only preflight passed all twelve endpoints, 72 candidate views and 48 unique generation prompts; EOS is 151645. A frozen protocol file is still absent, and the runner refuses inference without it and a clean committed snapshot. No diagnostic model inference has occurred.

## Second checkpoint: runner and control implementation

Fresh reviewer `/root/readout_runner_review` was given the proposal, actual scorer/runner/fixtures and the prior review's concrete issue. Read-only scope permits fixture/preflight runs with the real tokenizer, excludes weights/model inference and sealed material, and requests exact identities, commands, prioritized faults and unresolved limits. This is the second bounded review round; do not imply clearance while its response is pending.

Requested snapshot hashes:

| Source | SHA-256 |
| --- | --- |
| `pilot/syntax/run_readout.py` | `9f0ea3c3a4488bfe0be62e2f14040acd84c2ec76052e05a813dcfb7e8ebbb89f` |
| `pilot/syntax/readout_fixture.py` | `7ab7e05090a268b507dc6dc1d06faa0f14ae5f8d2045d43bafb97be6b700b96b` |
| `pilot/syntax/readout_artifact_fixture.py` | `2bef8be0e0254b84384d8acb6346f054498d51f18719e41a4f7363bd6ca9a831` |

The reviewer obtained direct source access, inspected the listed files and relevant rendering/model/resource/serialization dependencies, and executed all three requested fixture/preflight commands successfully. No weights, model inference, held-out data, repository edits or external communication were used. It confirmed fresh no-cache branches, causal positions, prompt sharing, evaluator truth separation, EOS/cap handling and tokenizer-decoding binding for outer and repeated records. It did not grant approval or establish semantic validity.

It reproduced two additional audit gaps using inline Python controls on the real-tokenizer synthetic artifact, restoring temporary contents afterward:

1. Set selected first-step log probability to -50 nats and runner-up to -51 nats in ordinary and repeat branches, while retaining candidate probabilities -0.127004 and -2.127004 nats. After rebinding the event checksum, audit still returned computational consistency. Selected/runner-up metadata were checked against each other but not against the known candidate probabilities. Require same-ID consistency, dominance over every known candidate and the lower-ID tie rule.
2. Supply a matching archived `run_readout.py` snapshot containing only a comment and record its digest, while executing the different current runner. Audit accepted archival availability as executable identity. Require actual live audit dependencies to match measured hashes or execute the measured snapshot in isolation; retain archive availability as a separate property.

Residual limits: retained top-two metadata cannot independently prove later-step argmax over the full vocabulary; actual implementation and synthetic-loop controls support that operation. The resource guard polls every 0.2 seconds and exits 75, so retain stderr and terminal exit status to distinguish resource interruption from model failure. Neither issue demonstrates faulty actual inference or semantic instrument validity.

Actual successful commands were `readout_fixture.py`, `readout_artifact_fixture.py D:/ic-data/qwen-1.5b-instruct`, and `run_readout.py --model-dir D:/ic-data/qwen-1.5b-instruct --preflight`, using `D:/ic-data/venv/Scripts/python.exe`. Reviewed proposal hash was `a42e799280e2444d1dbee8015eebf47cdfe490f723101cf6677192ac6366a65c`; data/scorer/runner/fixture identities matched the tables above. The initial base remained `5581953`; the same reviewed draft bytes were subsequently committed as `c22ee56`.

### Reproduction, fixes and final disposition

The investigator independently reproduced both accepted corruptions before editing production code. New first-step checks bind selected and runner-up probabilities to every retained candidate: matching token IDs must agree within 1e-6 nats, ordering must dominate known candidates, and exact ties must respect lower token IDs. This is a numerical integrity addition, not a changed scientific threshold. The synthetic positive fixture was adjusted so its selected/runner-up values remain above its known candidates, including exact 0.35-nat sentinels.

The audit now requires current bytes of the five executable dependencies (`run_readout.py`, `readout.py`, `screen.py`, `modeling.py`, `continuations.py`) to match their measured hashes. Their identities must all be present. Archived source availability remains sufficient only for other recorded, unexecuted sources; a future reanalysis with changed executable code must restore the measured sources in an isolated checkout, not silently execute replacements.

The expanded real-tokenizer synthetic artifact fixture passed and rejected eighteen rebound corruptions, including impossible first-step choice, same-ID discrepancy, a candidate beating the recorded runner-up, archived-source fallback and a missing executable identity. Ordinary positive/null/parser/decision-boundary and normalized-logit loop controls passed. A fixture-only variable-shadowing error during this expansion was corrected before the passing rerun; it produced no model output. All source/data scientific criteria remain unscored. After these two bounded review rounds, the validity-critical findings are resolved by explicit invariant checks and concrete controls; no additional review approval is invented. Freeze a development batch with these limitations and retain its full stderr and terminal exit status.
