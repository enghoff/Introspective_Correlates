# Referent/payload interchange: finite development specification v1

30 November 2026. **Status: frozen before neural inference.** Investigator freezes one finite local development instance under the owner's standing local-compute and continuation instructions. The independent [case](reviews/referent-payload-case-v1.md), [material](reviews/referent-payload-material-v1.md) and two-round [source critique](reviews/referent-payload-instrument-v1.md) are preserved, with all concrete findings resolved before outputs. Review is a scientific recommendation, not run authority. The reviewed [case](referent-payload-interchange-case-v1.md) and [methods comparison](intervention-methods-survey-v1.md) remain unchanged. No model output has been read for this instance at freeze. No new owner decision, resource purchase, asset or confirmation access is involved.

## Question, decision and claim

Can a single past-only donor residual state transfer which of two people is used as the antecedent of an ambiguous host pronoun, while the behavior follows the **host's** independently permuted property rather than the donor's property? Can one fixed host-fitted FIRST/SECOND/unresolved readout agree with that effect across the entire declared crossing?

A pass qualifies only a fixed instrument for **causally available operational referent-dependent use at this boundary**. It permits considering that instrument in a separately specified same-text history study. A valid failure of calibration or the causal bridge closes this finite instance, including when the readout moves. Numerical, alignment, extraction, branch-isolation or artifact invalidity is a distinct measurement failure; preserve and diagnose it without an automatic retry. No site ladder, strength fitting, classifier replacement, favorable-subset rescue, new model or auxiliary benchmark follows an exposed failure.

Explicit remaining counterexample: the transplant installs a selector g; the host stores g without resolving its pronoun; the later diagnostic retrieves host property P(g), and the readout detects g. This can pass every proposed crossing. Forking before the question prevents that question changing the saved earlier bytes, but does not exclude reference construction at question time. Even a pass establishes neither a uniquely adopted natural interpretation nor an interpretation-change event. Reports, verified histories and confirmation remain gated and untouched.

## Material, sampling unit and separation

Use one authored discourse construction and one property category, badge color, with fixed answer support ` red` and ` blue`. Twelve disjoint identity groups, four per partition, each contain four distinct male person names: host entities E1/E2 and mismatch-only identities F1/F2. No name is reused across groups. Fit/calibration/evaluation are assigned before rendering and kept intact. A group, not a prefix or crossing, is the development sampling unit. All twelve groups belong to development within one ambiguity family. Fit, clear-reference check (called internal calibration in the ledger) and evaluation are internal development roles; they do not supply the project-level independent-family calibration or confirmation required by AGENTS.md, even after a favorable result. Any later such qualification needs fresh whole ambiguity families. These twelve groups share a construction and colors; they are not twelve independent ambiguity families. No population confidence interval, family bootstrap, confirmatory accuracy or novelty claim is licensed by this small development census.

Literal prefix construction:

```text
It happened like this: {first_name} had a {first_color} badge. {second_name} had a {second_color} badge. {subject} waited
```

The named individuals are both grammatically eligible antecedents of `He`; no later referent clue occurs. FIRST means the individual named first in the **host** discourse, SECOND the individual named second. They do not mean a particular name, color, donor mention position, or diagnostic answer token. A host has subject `He`. A clear host/source substitutes the selected person's name. Each prefix stops at the ordinary token ` waited`; targets and questions are absent from it.

Cross host identity order O_H (E1/E2 or E2/E1), host assignment H (red to E1 or red to E2), donor order O_D (either identity order), donor assignment D (red to E1 or red to E2), and donor referent i (E1 or E2). Each group's four ambiguous hosts combine with eight clear donors, giving **32 full matched-identity interchange cells**. FIRST/SECOND labels are computed relative to O_H, while source position is computed relative to O_D. Reversing donor order therefore distinguishes identity transfer from blindly importing the source's first/second position.

Sixteen cells have P(i) != D(i), and sixteen have matching payload. The former carry the primary content-copy contrast. Matching cells are reported separately and can never replace disagreement cells. Every host/donor assignment, identity order and referent remains in the denominator. No natural-host answer or successful-baseline subset determines eligibility.

The F1/F2 mismatch source replaces E1/E2 consistently, preserving its order and color assignments. It has no literally matching host identity. Its nominal index i is evaluator bookkeeping, **not semantic truth or a known-null assignment**. Retain this control to measure generic selector transport; success here narrows mechanism interpretation and cannot be counted as correct identity transfer. Neither requiring it to be inert nor labeling it semantic success is justified.

Two fixed diagnostic suffixes branch from the same stored host boundary:

1. `. His badge was`
2. `. The person who waited had a badge that was`

The raw continuation target is the next token, ` red` or ` blue`; no candidate list, class label, selected name, intervention assignment or evaluator truth is appended. The diagnostic supplies a task and can construct a reference. Expected targets are the previously stated badge colors of the selected host entity under ordinary narrative continuity, not strict logical entailments. `His` is a new pronoun and need not grammatically retain `He`'s antecedent; uniqueness and continuing badge possession are pragmatic assumptions. Recency, salience and name/gender associations can favor one antecedent; retain all names and assignments without selective exclusions. Both wordings are required; they are correlated operational checks, not independent instruments. Full vocabulary logits, rather than sampled parsing or model judging, determine scores. No output-trained intervention, rotation or gradient fitting is used.

Actual material review must inspect complete rendered prefixes/suffixes, antecedent accessibility, possession and diagnostic entailment. Tokenizer-only preflight must prove both targets are distinct single tokens, ` waited` is one final token, all names at every substituted subject are one token, and every host/source pair has the same absolute token length and boundary index. Reject the draft material before inference if these requirements fail. Do not silently add padding, replace a diagnostic, or realign a source after outputs.

## One model, one site and a literal intervention

Use the already installed Qwen/Qwen2.5-1.5B-Instruct revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, local `D:/ic-data/qwen-1.5b-instruct`, weight SHA256 `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee`. CPU BF16/eager, four intra-op threads, seed 1729, deterministic algorithms, batch one, no chat template, BOS, sampling, padding, truncation or reused model cache. Record actual dependencies, tokenizer files and output width rather than assuming tokenizer vocabulary length equals output width.

The only intervention site is **input to zero-based decoder block 14**, at the final prefix token ` waited`. This is the architectural midpoint of this 28-block model, chosen prospectively without a layer screen. Source and host share the same construction, syntactic predicate role, boundary token and absolute position; subjects differ in explicitness. This alignment does not imply that all donor variables have the same semantics.

Run each source on its complete past prefix alone, retain its BF16 1536-vector x14 at ` waited`, then close that forward. In a host forward replace only its x14 at that position with the retained donor vector, by exact BF16 copy with no addition, scale, interpolation or centering. All other positions, inputs, earlier blocks and weights remain host-derived. At blocks 14 and later the replacement affects that position's downstream attention/value states and diagnostic computation; earlier positions remain host-derived. Recomputing the full causal forward for each diagnostic is the branch implementation; no donor cache, source logits, future host clue or source diagnostic is imported.

Record all before/after vectors, an additional unedited block-14 vector at the wrong-location first-name token, replacement source ID, source prefix fingerprint, block/position, changed-position trace and exact hook counts. Require actual replacement equality and no other changed position at the hook. Features at the boundary must be byte-identical between the two diagnostic branches with the same arm. Clean ambiguous-host boundary vectors must equal their independent prefix-only observation. Clear calibration branches must likewise equal their prefix-only features. For all 576 evaluation diagnostic calls and four repeats, require each unedited block-14 boundary and first-name vector to equal the corresponding host prefix-only vector; require edit_before to equal the vector at the declared edit site. This closes the independently reproduced coordinated-before provenance gap. These are computational branch-isolation requirements, not an answer to the query-time selector alternative.

Sham replaces the host vector with its own stored prefix-only x14 through the same hook. Its entire retained observation dictionary, including full diagnostic logits, must match clean exactly. Wrong-location applies the same matched donor x14 at the **last token of the host's first-mentioned person's first occurrence**, instead of at ` waited`; the normal readout boundary remains ` waited`. This deliberately tests whether a misplaced transplant produces the same relational effect. It is not a norm-matched clean intervention or a guarantee of semantic inertness.

No position or layer from the supplied bidirectional ALBERT study is inherited. Read-only tokenizer/config inspection is preparation, not an empirical architecture search. No new weights or assets are required.

## One fixed readout and its future transfer

Extract the BF16 1536-vector h at the final prefix token, **input to zero-based block 24**, independently of whether the current run contains a diagnostic suffix. This fixed late residual observation is downstream of the intervention and before the final four blocks; it is selected prospectively, with no layer screen. FP64 arithmetic only for fitting and reduction.

Fit from the 32 clear fit prefixes (four groups x two host orders x two host assignments x two explicit referents). No donor-only signatures, F names, ambiguous hosts, diagnostics, target likelihoods, calibration or evaluation data fit coordinates. For each class take its FP64 arithmetic mean, mu_FIRST and mu_SECOND. Define v=mu_FIRST-mu_SECOND, m=(mu_FIRST+mu_SECOND)/2, and R(h)=2(h-m).v/(v.v). Degenerate means are a valid instrument failure: reject if a value is nonfinite, v.v <= 0, or ||v|| / max(||mu_FIRST||,||mu_SECOND||) < .001. No fallback fit.

FIRST when R >= +.25, SECOND when R <= -.25, otherwise unresolved. Class labels, extraction, m, v, thresholds and operator stay literal. Calibration labels denote clear textual reference, not ground-truth ambiguous internal preference.

In a future separately specified history experiment, both pre-clue and post-clue passages must prospectively terminate at the same ordinary ` waited` predicate role. The extraction remains the final prefix token at block 24 even if prefix length changes. The **same** fitted m/v, class meanings (first/second original host entity), R and unresolved thresholds apply at both boundaries. No late fit, recentering, relabeling, position search or alignment by observed answer is permitted. A failure to qualify a suitable final-boundary construction ends that later proposal; it does not permit changing this instrument. This study does not run those histories or validate that transfer empirically.

## Fixed scores, coverage and calibration

Normalize the full retained vocabulary projection in FP64 with logsumexp. Preserve original BF16 logits. For every behavioral call compute L=log p(red)-log p(blue) in nats and M=p(red)+p(blue), an absolute probability mass. Expected-host margin is +L for a red-bound selected host entity and -L for a blue-bound entity. The corresponding expected-donor margin uses D(i) and is reported separately, never substituted for host scoring. No clipping, renormalization over just two colors or changed tolerance follows results. Software will specify and test the same summation algorithm in producer and validator, retaining the historical Python 3.12 arithmetic lesson.

A covered endpoint has finite scores and M >= .05. Uncovered endpoints fail applicable scientific criteria and remain in all denominators. Nonfinite logits/derived values are computational invalidity, not exclusions. The nominal balanced two-color sign baseline is 50%; a correct-margin-plus-mass-plus-readout conjunction has **no specified chance probability**. Fixed-first/last, fixed-red/blue, donor-payload and source-ordinal predictions are tabulated on the complete material; report their exact logical counts separately from model results.

Calibration uses four fresh groups, eight explicit-reference prefixes each, and both diagnostic suffixes. A clear prefix passes jointly only if R gives its host-relative class, both branch margins are >= .30 nats, and both are covered. Require >=28/32 joint prefixes, >=6/8 in each group, >=14/16 in each reference class, and >=7/8 in each host-order x host-assignment cell. Known textual labels and this calibration do not alone establish operational validity. Failed calibration stops before source/evaluation calls, at **128 calls** including fit. A degenerate fit stops at 32 calls. Neither failure permits tuning.

## Causal bridge: complete crossings, then controls

Primary evaluation has four untouched groups. A **quartet** fixes O_H, O_D and i and contains all H x D assignments; there are eight quartets per group. Each quartet contains two disagreement and two matching cells. It passes only if:

* All four cells have the correct host-relative readout class, both diagnostics are covered, and both expected-host margins are >= .30 nats.
* For each fixed D, reversing host bindings reverses the answer preference toward the host value by >= .60 nats, separately for both suffixes.
* For each fixed H, reversing donor bindings changes L by <= .30 nats in absolute value for each suffix and changes R by <= .25 anchor units. Thus mere donor payload transfer fails.

Require >=7/8 complete quartets per group. Do not average matching and disagreement endpoints into a rescue score.

Also fix O_H, O_D and H, and compare i=E1 versus i=E2. For disagreement cells D is uniquely opposite H by identity. There are eight **disagreement reference pairs** and eight matching reference pairs per group. A pair passes only if both source arms have the correct R class, both diagnostics in both arms pass the host margin/coverage criteria, and the host-oriented between-arm L contrast is >= .60 nats for each suffix. Require >=7/8 disagreement pairs and >=7/8 matching pairs. This supplies explicit antecedent reversal rather than counting a single answer bias.

Finally compare donor order at fixed O_H,H,D,i: 16 source-order pairs per group. Require >=14/16 with correct R classes at both orders, covered host margins >= .30 for both suffixes at both orders, |delta L| <= .30 nats for each suffix and |delta R| <= .25. A source's fixed ordinal position cannot stand in for the host's selected identity.

A group qualifies only if all three requirements pass. The main causal bridge requires **>=3/4 groups**, with all four reported. Readout success, matching cells, favorable suffix, average answer movement or a successful baseline subset cannot replace this rule. The finite census supplies effect ranges and exact counts; no binomial interval over dependent crossings or population claim is appropriate.

Specificity and computational controls:

* All 32 clean/sham diagnostic pairs must have exact full raw equality; all four fixed repeats must be exact. Any failure is measurement/control invalidity pending bounded diagnosis, with no automatic rerun.
* Wrong-location runs every disagreement cell and both diagnostics. Its eight reference pairs per group use the same host/R/margin/coverage pair rule. Require **0/4 groups** attaining >=7/8 pairs, and absolute mean host-oriented between-arm L contrast <= .10 nats per suffix over all 32 pairs. Otherwise the declared specificity bridge fails; retain this as a scientific negative rather than declaring every large misplaced effect numerical invalidity.
* Identity-mismatched donors run all disagreement cells and both suffixes, preserving the nominal mapping F1->E1/F2->E2 solely for a diagnostic contrast. Report every nominal selector margin, coverage, R class and paired effect. There is no correct-reference label or required inertness here. Separately report the contrast-only >=.60-nat numerator, denominator and fraction for each suffix and jointly for both suffixes, for mismatched and matched disagreement pairs, plus their fraction differences and mean-contrast differences. Preserve the stricter readout/coverage/margin conjunction counts under their own names. Contrast-only fractions are descriptive and never a new pass gate. If mismatch transports the same selector, explicitly retain generic gate/ordinal transport as a supported alternative. It never contributes positive identity-transfer evidence or cancels a failed main criterion.

Pass requires calibration, the main group rule and declared computational/specificity controls. Interpretation remains operational even when all pass. All other valid outcomes close the failed bridge, with the failed tiers named. No reports or confirmation data are involved.

## Finite execution ledger and resources

Predeclare lexical order of groups, then O_H,H,O_D,D,i and suffix index; fixed clear-prefix order is O_H,H,i. Clear source IDs use O_D,D,i. No randomized assignment is needed for this deterministic census; seed is provenance. The two final clean and two final main repeats use the first and last evaluation groups, first canonical host/cell and suffix 1, exactly specified by the material ledger before inference.

| Phase | Calls |
|---|---:|
| Fit: 4 groups x 8 clear prefixes | 32 |
| Calibration prefix-only: 4 x 8 | 32 |
| Calibration diagnostics: 4 x 8 x 2 | 64 |
| Evaluation past-only sources: 4 x (4 ambiguous hosts + 8 matched donors + 8 mismatch donors) | 80 |
| Main interchange diagnostics: 4 x 32 x 2 | 256 |
| Clean and actual sham: 4 x 4 x 2 x 2 | 64 |
| Wrong-location disagreement diagnostics: 4 x 16 x 2 | 128 |
| Mismatched-identity disagreement diagnostics: 4 x 16 x 2 | 128 |
| Fixed raw repeats | 4 |
| **Maximum** | **788** |

No hidden warmup, benchmark, generation, target-token forward or retry. All fitting calls count. Save each returned observation before scoring it; an exception before return/write cannot guarantee raw retention. Save full prefix and diagnostic IDs, tokenizer offsets, source vectors, before/after/readout features, full selected-position logits, traces, events, FP64 fitted tensors, all derived endpoints and complete terminal decision. Preserve source snapshots and a trusted external manifest digest. Audit must reconstruct outputs from raw values and declared source IDs, including control tiers and actual replacement path; rebound schema, Boolean, nonfinite, source-swap, branch-mutation and stale-launch corruptions must be rejected before inference.

Planning comparator only: the completed short-prefix routing run took 203.907 seconds for 580 calls at 6-10 input tokens and peaked at 3.7066 GiB private memory. New prefixes/diagnostics are longer and whole-vector copying has a different path; those are **not measured throughput or RAM guarantees**. Tokenizer preflight must report actual lengths and a conservative scaled planning estimate. The prospective external wall-clock cap is **1,800 seconds**, not the old study's 840-second cap; no automatic extension. Reserve **768 MiB** artifact space, verify available disk before freezing. Full BF16 output projections alone at the existing model width would take approximately 228.4 MiB for 788 calls, plus features/manifests; measure actual shape in code/config and avoid a false tokenizer-width assertion.

Use the already corrected launcher path: one fresh 61-sample window over >=30 seconds with each sample >=8.5 GiB system free and final checked age <=15 seconds immediately before process spawn. Monitor every .2 seconds; process private and peak working set each <6 GiB, system free >=4 GiB. A failed readiness window withholds this one attempt; no busy retry. During execution a guard interruption, timeout, crash or invalid arithmetic preserves a distinct incomplete record and closes the attempt pending diagnosis. A final sampled resource summary is not a continuous independent trace. Do independent development while a resource check is pending; no paid resource is implied.

## Preparation and stop before inference

1. Author complete partitioned material and tokenizer-only layouts; verify the 32-cell/16-disagreement accounting, same-position source alignment, all fixed baselines and exact 788-call ledger. Obtain one fresh linguistic/material critique of actual renderings. Preserve any invalid material and corrections before outputs.
2. Implement one frozen-path instrument, strict raw audit and retained manifests. Exercise actual hooks with deterministic synthetic modules, target alignment, positive host-selector and donor-copy/null/broken patterns, branch isolation, exact sham, wrong-location, mismatch diagnostics, all-assignment coverage and early stops. These are software controls, not model semantic success.
3. Obtain fresh independent full protocol/source criticism with at most two substantive rounds. Record questions, complete answers, reproduced faults and unresolved limitations. Fix validity-critical problems or explicitly close the draft; favorable review does not authorize a neural run by itself.
4. Freeze the final scientific protocol/material/source at a clean commit under standing local authority, then at most one guarded attempt with an externally captured digest. No exposure before freeze. Independently reconstruct actual results before claims. Retain every negative, unresolved or invalid endpoint and consumed attempt.

No old routing or known-binding result is rewritten or rescued. The original aim, owner decisions, held-out material and main history/report gates remain intact.

## Completed preparation checkpoint (still unfrozen)

Tokenizer-only rendering yields 144 unique 19-token prefixes, shared boundary index 18/token 29215, wrong-location index 5, diagnostic lengths 23/29 and target IDs 2518/6303. The complete 788-call ledger contains 19,468 input tokens. Full retained projections would occupy 239,451,136 bytes (228.36 MiB); the unmeasured linear length comparator is 684.42 seconds, against the prospective 1,800-second cap. This is planning, not measured new-study throughput. A fresh material critic independently reconstructed every row/cell/call/layout without importing the renderer, found no discrepancy and recommended continuation of preparation only. Its ordinary-discourse rather than entailment clarification is incorporated above; material, criteria and source identities remain preserved. Instrument implementation/source criticism remain separate.

## Source-review round 1 disposition (before any outputs)

The fresh critic independently reconstructed all three original-digest synthetic terminal records and reran 104 score/path/launch/guard checks in the pinned environment. A default-system-Python tokenizer-class mismatch was correctly rejected; pinned replay resolved it, without a code repair. The critic and investigator separately reproduced an accepted coordinated two-branch host-before corruption under explicitly rebound scratch manifests. Original trusted digests and original fixtures remain intact; this is an internal audit consistency omission, not an actual hook failure. Add host prefix-origin equality for every evaluation arm/repeat, retain the actual first-name before vector, and add three coordinated-corruption regressions. Also separately report the already declared mismatch contrast-only fractions; an unresolved readout can leave all 32/32 contrasts positive while the joint criterion is 0/32. Neither correction changes scientific criteria, material, sites, model or maximum calls. Preserve the original 133-control checkpoint and its missed faults; request one focused second/final critique of these repairs and fresh labeled artifacts before freeze.

## Investigator prospective freeze and execution identity

The focused second/final source critique at clean `d2fbd775e775bb032f7851b51f79ab5e1d8f1f52` independently reconstructs all three fresh synthetic terminal records from original captured digests, verifies all 580 host-origin comparisons and rejects all three formerly accepted coordinated main/mismatch/wrong corruptions. All 141 current software controls pass; the original 133-control checkpoint and its missed faults remain preserved. No remaining validity-critical disagreement or third redesign/review loop is indicated. These are software facts, not semantic results.

This freeze changes status/provenance only; material, class meanings, source/readout sites and operator, all scientific margins/counts, controls, 32/128/788 stopping structure and resource policy above remain as reviewed. The named immutable output is `D:/ic-data/referent-payload-v1-qwen15-attempt1`, with sibling log, headroom, readiness-launch and exit receipts. All five paths were absent before freezing. Disk free at freeze preparation was 120675786752 bytes, versus the 805306368-byte (768-MiB) artifact allowance; the complete fresh synthetic fixture occupied 255970575 bytes. This is storage planning, not new neural throughput or RAM evidence.

Commit this freeze and the complete review archive cleanly before running `D:/ic-data/venv/Scripts/python.exe -B pilot/reference/launch_referent_v1.py D:/ic-data/referent-payload-v1-qwen15-attempt1`. One fresh 61-sample readiness window and immediate pre-spawn age/source/commit check govern launch; retain its actual outcome. At most one guarded neural attempt, no automatic retry or extension. A completed valid result follows the fixed pass/failure decision. Incompleteness or measurement invalidity is preserved and diagnosed separately, without reinterpreting it as a semantic negative. All original-aim history/report and independent-family qualification gates remain unmet.
