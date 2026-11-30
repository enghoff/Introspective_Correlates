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

Status on 30 November 2026. **Interpretive histories remain unqualified; introspective self-report is untested.** The last completed [noun-routing experiment](docs/results/causal-role-routing-v1-1/README.md) ran all580local calls within guards. Clear calibration passed31/32, but each edit route and their joint switch qualified0/4groups against>=3/4required. Production audit and independent raw reconstruction agree. Close this failed validity bridge; readout movement does not qualify interpretation or introspection. Preserve the original64-call numerical failure, exact repair and separately frozen recovery. Earlier routes and their distinct limits remain in the [qualification map](docs/qualification-evidence-map.md).

The current [referent/payload development study](docs/referent-payload-development-v1.md) was frozen before output after141software controls and two bounded instrument reviews. [Both permitted standard-loading readiness windows](docs/results/referent-payload-v1-withheld-resource1/README.md) withheld launch: each0/61samples met8.5GiB, cumulatively0/788study calls. No scientific model output exists and no model is running. This is resource withholding, not a negative scientific result; the scientific protocol and criteria remain unchanged.

Separate [mapped-CPU engineering preparation](docs/results/mapped-cpu-engineering-preparation-v1/README.md) passes83software controls after two reproduced audit omissions were repaired. The focused final engineering review is complete, but its [single readiness window withheld launch](docs/results/mapped-cpu-preflight-v1-withheld/README.md):30/61samples met6GiB, free5.890-6.208GiB,0/3engineering forwards. Actual mapped parity and throughput remain unmeasured. No mapped-loader scientific substitution, new checkpoint, paid compute, report or confirmation evaluation is authorized by a software pass. Standing local continuation and the next action are in the [plan](docs/plan.md).
