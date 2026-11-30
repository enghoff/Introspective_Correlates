# Introspective correlates

**Research question:** Can a language model accurately report that its own interpretation changed, when the same input and final answer can arise through different internal processing histories?

This is a proposed mechanistic-interpretability study inspired by research on neural correlates of consciousness. The motivating human experience is a meaning suddenly coming into focus. We will test whether reports of reinterpretation track an identifiable internal event, and whether that event can be causally separated from comprehension, confidence, surprise and report generation. Functional introspective access is the primary empirical claim; phenomenal experience remains an open scientific question.

## Experiment in brief

Consider “She waited by the bank until the canoe arrived.” With identical tokens, induce different initial interpretations of *bank* by a brief intervention before the disambiguating clue. Verify the initial state independently, remove the intervention, then establish that both runs arrive at the correct river interpretation. Branch the computation before introducing the reporting question. Compare ordinary comprehension against a balanced report of whether the clue changed or confirmed the earlier interpretation. Test whether the report tracks actual revision rather than the experimental assignment.

The decisive result would be above-chance discrimination of verified changes versus confirmations on held-out passages, evidence that the report depends on the relevant state, and preservation of comprehension. A precise null with validated instruments would also be informative.

## Research programme

1. Survey prior work and establish the smallest reproducible experiment.
2. Qualify independent measures of initial and final meaning on development material.
3. Demonstrate two verified interpretive histories for identical input.
4. Test reports with blinded assignments, sham and matched controls.
5. Locate and intervene on candidate representations; distinguish direct influence on report wording from introspective access.
6. Freeze the protocol and evaluate on fresh material; replicate across model families if warranted.
7. Prepare a paper or technical report with all findings, including failures.

Start with open weights and PyTorch/Transformers. Gemma 3 4B IT with Gemma Scope 2 is the interpretability candidate; Qwen2.5-1.5B-Instruct is a lightweight pilot and OLMo 2 7B supplies an option for training-stage comparisons. Final model choice follows qualification, not convenience alone.

## Project records

- [Study design](docs/study-design.md) — proposed hypotheses, interventions, measures and decision criteria.
- [Prior work](docs/prior-work.md) — literature leads and novelty boundaries.
- [Plan](docs/plan.md) — milestones and status.
- [Decisions](docs/decisions.md) — dated decisions and changes.
- [Working rules](AGENTS.md) — research conduct and reproducibility.
- [Perception inheritance](docs/perception-inheritance.md) — provenance and adapted methods.

Status on 30 November 2026. The finite [history-priming assay](docs/results/history-priming-v1/README.md) completed all 260 calls within local guards. Across 16 authored links, A/B/P passed but the nominative diagnostic N=-0.306729 nats failed >=+0.10 required; every N family-deletion mean also failed. Trusted-digest audit and [independent raw reconstruction](docs/reviews/history-priming-result-v1.md) agree. Close this assay without carrier patching or stimulus/model/threshold search. Earlier lexical, response-format, native-proxy and shortcut-confounded published-QA routes remain closed. Comprehension, verified histories, reporting and causal introspection remain unqualified/untested. The [evidence map](docs/qualification-evidence-map.md) distinguishes failed instruments from software controls and incomplete attempts. The bounded reassessment rejected an auxiliary binding benchmark without inference; the [methods synthesis](docs/qualification-methods-synthesis-v1.md) records the missing transfer and [human-methods comparison](docs/human-measurement-analogues-v1.md) sharpens construct requirements. A subsequent [incremental syntax source audit](docs/results/incremental-parse-source-v1/README.md) closed the supplied terminal-parser path without inference. The [estimand contract](docs/incremental-interpretation-estimand-v1.md) identifies the next construct gap: a pending attachment is not a verified opposite reading. A [boundary-relation truth audit](docs/boundary-relation-truth-audit-v1.md) also closes that interpretation-measure proposal before fitting: a concrete positive semantic-validity contrast is still missing. A subsequent [causal noun-routing case](docs/causal-role-routing-case-v1.md) has a favorable specification-only critique; its [finite development protocol](docs/causal-role-routing-development-v1.md) is frozen after independently inspected material, two bounded source-review rounds and [109 current software controls, including the later fault regression](docs/results/causal-role-routing-software-v1/README.md). The [one local attempt](docs/results/causal-role-routing-v1-incomplete/README.md) saved 64 fitting forwards, then stopped before calibration on a probability-summation consistency fault. This is incomplete measurement, not a semantic failure; independent fault review and bounded software repair are in progress, with no model running or automatic retry. A switch could still be an installed noun-selection gate, so natural attachment validity remains pending. The new development freeze does not qualify attachment or histories. See the [plan](docs/plan.md).
