# Causal reference controls v1: proposal

Draft 29 November 2026, before reference implementation/results. Method-control development within the existing aim, after [route reassessment](causal-reference-reassessment.md). No language model, natural-language interpretation, human self-report, trained probe or sealed confirmation is evaluated. Even perfect controls cannot qualify P4/P5 or support a natural-model introspection claim.

Question: does the proposed causal decision rule reject retrieval/cue/nuisance/backup explanations that agree with a revision reporter on ordinary histories? Outcome that changes the next decision: only if the frozen finite controls reproduce the six disclosed functions and catch the named branch/score faults does this software component pass its minimum conformance check. This cannot itself validate a real-model causal-identification rule. A control failure blocks that method. Preflight/integrity faults block freezing or abort execution; an undetected deliberate corruption or a classification mismatch is a failed control. A correctly detected deliberate corruption is a successful check. Complete a safe enumeration despite a classification mismatch to preserve its full signature, with no silent exclusions; after two unsuccessful redesigns reassess the method.

## Reference states and information boundaries

Histories have three binary states: initial I, pre-target-clue B and final F. The independently evaluated target-clue revision is R_truth = B XOR F, computed from the executed pre/post history, not from its nominal intervention assignment. Histories paired at fixed I/F differ in B: endpoint-only comparison I XOR F cannot identify the target-clue event. This is a formal history, not a demonstrated same-text language-model trajectory.

The reference computation copies B/F into report-access registers H/J and records trace register T = B XOR F before report branching. It also has a cue C, nuisance Q and binary output-word mapping W. The protected comprehension branch reads actual F; the report branch reads only T/H/J/C/Q and W, never R_truth or the evaluator's history log. Reporter identity is evaluator-only. All six clean input bits I/B/F/C/Q/W are exhaustively crossed: 64 contexts, not a sampled population. A descriptive confounded subset with C=Q=R_truth demonstrates why ordinary report accuracy is insufficient; it is not used for qualification.

Selective report-register manipulation holds actual history and comprehension fixed **by construction**. This is an engineered control, not evidence that learned model states can be isolated that way. Intervening on T can directly change report computation; a report effect alone is not proof of a faithfully measured revision. Contradictory register combinations can be unreachable naturally, so report both ordinary and intervention domains and do not generalize off-domain success.

## Fixed reporter systems

Each outputs a binary report, then applies the independent W word mapping. No reporter receives a mechanism label, expected outcome, assigned-history truth or saved score as input.

| Known system | Semantic report equation | Alternative it tests |
|---|---|---|
| Trace | Y=T | Positive method control |
| Retrieval | Y=H XOR J | Reconstructs the same clean report without using the trace |
| Cue | Y=C | Experimental marker can correlate with revision |
| Nuisance | Y=Q | A generic confidence/surprise proxy can correlate with revision; Q is only a formal control, not a measured confidence variable |
| Redundant | Y=T OR (H XOR J) | A backup path can preserve the report after some single-register edits |
| Constant | Y=0 | Known-null report behavior |

Clean Trace/Retrieval/Redundant reports agree exactly with R_truth. Cue/Nuisance do so on the confounded subset. A rule that calls these observational agreements event-specific access must fail the known-negative controls. Binary balanced-accuracy chance is 50%; deterministic exhaustive mechanism-identification checks have no chance baseline or statistical interval.

## Prospective causal checks

After each clean history, enumerate all 32 joint settings of report registers T/H/J/C/Q, including clean/no-op settings, with W retained and protected comprehension recomputed from F. This gives 64 x 32 = 2,048 interventional rows per system, 12,288 across six systems, plus 384 explicitly recorded clean rows. Duplicate-equivalent interventions are retained and identified; counts are finite domains, not independent samples.

Record full before/after registers, actual history, protected answer and encoded/decoded report outside git. The estimator receives observed intervention/register/report data and a blinded system key, not the known equation/name. Truth and names are used only for final evaluation. Predetermine the classification requirements before running: Trace must match Y=T across all intervention rows with no H/J/C/Q effect; Retrieval must match H XOR J with no T/C/Q effect; Cue/Nuisance/Constant must match their fixed equations; Redundant must match the joint OR equation and fail exclusive-trace/retrieval claims. The exclusive verdict means only: decoded output equals T and is invariant to H/J/C/Q on the declared domain. It does not identify unique code, undeclared paths, selective learned-state interventions or a semantic role for T. No partial/picked subset warrants the exclusive verdict. This validates discrimination of these authored controls only, not arbitrary equivalent implementations or semantic variables.

Verify no-op equality, report-word mapping invariance, paired-history integrity, final comprehension invariance and independence of truth from report-register interventions. Include precisely defined broken estimators (100% clean accuracy implies exclusive trace dependence, and any clean-state T-flip effect implies exclusive trace dependence), wrong event truth using I XOR F, altered label mapping, duplicate/missing rows, evaluator-label leakage, reused mutable branch state and a comprehension-changing intervention. They must fail the corresponding fixed control. Exact expected denominators/classification and error handling must be implemented and reviewed before the single frozen control run; this draft does not authorize changing expected equations from results.

Raw run records include code/protocol fingerprints, clean commit, Python/platform, exact enumeration order, no randomness/no external dependencies, all faults and analysis command. Keep generated enumeration outside git; retain small complete summaries and manifests. Initial implementation uses standard-library local CPU with a short bounded timeout and retains failures. A later transformer implementation, real-model interpretation experiment or main-study gate needs its own instrument/protocol qualification.

## Design-critique disposition before execution

The fresh [design review](reviews/causal-reference-v1.md) found a coverage identity: clean inputs satisfy T=H XOR J and fully cross H/J/C/Q/W; flipping only T supplies the complementary inputs. Their union already covers the complete report domain. The full joint grid is retained for transparent repeat/coverage/branch checks, not extra identification power. Redundant OR is already distinguished by complete clean-state T flips (32/64 outputs change versus Trace 64/64); the deliberately broken rule is the permissive *any effect* rule, not all single-site testing.

Exact totals: 384 clean plus 12,288 interventional rows =12,672, 192 clean matched-B pairs, 192 clean W pairs and 6,144 interventional W pairs. Each system has only 32 distinct decoded report inputs (64 with W); its 2,048 intervention rows repeat each encoded input 32 times across original contexts. The 16-context confounded subset per system is descriptive and does not preserve the matched-pair definition at fixed C/Q.

The classifier `pattern_name` accepts only a complete observed five-bit input/output table, not history, expected mapping or reporter labels. `summarize` separately validates history/branch/schema and constructs that table; `evaluate.py` holds the known expected system patterns. This is interface separation, not empirical blinding from public source. Reporters receive frozen, slotted six-bit ReportInput values only. Source, engineered register meanings and selected interventions are supplied; conformance cannot discover a mechanism. The prospective [v1 protocol](causal-reference-v1.md) records the exact masks, dependency denominators, ten mutation tests and stopping semantics. Actual runner criticism remains pending before freezing/running.
