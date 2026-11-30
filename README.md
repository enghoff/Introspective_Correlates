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

Status on 30 November 2026. The [noun-routing recovery](docs/results/causal-role-routing-v1-1/README.md) completed all 580 local calls within guards. Clear calibration passed 31/32, but both edit routes and their joint switch qualified 0/4 groups against >=3/4 required. Production audit and independent raw reconstruction agree. Close the failed validity bridge; readout movement does not qualify interpretation histories or introspection. The original 64-call numerical failure, exact repair and separately frozen recovery remain preserved. Earlier lexical, syntax, response-format, native-proxy, priming and shortcut-confounded routes remain closed, with distinct evidential limits in the [qualification map](docs/qualification-evidence-map.md). Introspective self-report remains untested. A [bounded primary-source intervention comparison](docs/intervention-methods-survey-v1.md) is complete; the [referent/payload case](docs/referent-payload-interchange-case-v1.md) has now received a fresh specification-only critique, and its [finite development protocol](docs/referent-payload-development-v1.md) has complete tokenizer-checked material and independently reconstructed assignments. The [finite study](docs/referent-payload-development-v1.md) is now frozen after 141 software controls and two bounded source-review rounds; next is one fresh-readiness/guarded local attempt and independent raw reconstruction. No new study output was read before this freeze. No model process is running. Standing local continuation remains in the [plan](docs/plan.md).

Execution update: the [fresh RAM window](docs/results/referent-payload-v1-withheld/README.md) withheld the referent/payload launch: 0/61 samples met 8.5 GiB, free range 6.287-6.720 GiB, and 0/788 study calls ran. No model output exists. The frozen protocol is unchanged; local memory-engineering preparation continues without an automatic retry.

A later spot reading rose to9.65GiB. The [resource-only supplement](docs/referent-payload-resource-disposition-v1.md) permits one additional sustained8.5-GiBwindow and one unchanged CPU study attempt. The separate mapped-loader prototype remains unqualified and unused.

Both authorized standard-loading windows have now [withheld launch](docs/results/referent-payload-v1-withheld-resource1/README.md), cumulatively0/788study calls. Continue separate mapped-CPU engineering qualification; no model is running or scientific result available.
