# Study 1 — Access to one's own interpretive revision

Status: proposed, 2026-11-28. All thresholds and sample sizes below are candidates for calibration, not frozen acceptance criteria.

## Question and hypotheses

H1: a model's report of changed versus confirmed meaning predicts independently verified reinterpretation when the textual evidence and final reading are held constant.
H2: that report depends on internal activity representing the change or its retained trace, beyond the initial/final meaning, confidence, token surprisal and general intervention effects.
H0: reports are explained by prompt/linguistic priors, generic surprise, learned answer conventions or direct steering of report generation. A sufficiently precise null under a qualified instrument constrains functional introspection for the tested checkpoint.

Distinguish direct metacognitive access, inference from residual context, and report-generation bias. Any positive result is evidence about functional access under these conditions; an inference about phenomenal experience would require independent theoretical and empirical support.

## Stimuli and branching

Create lexical ambiguity and garden-path families. Begin with bank/river versus finance as an illustrative item, then construct varied senses and syntactic reversals with matched clues. Record plausible alternatives, exact token boundaries and unambiguous controls. Split by family before feature discovery, respecting paraphrase and template dependencies.

For each passage, assess the initial interpretation using independent forced-choice semantic continuations and a representation probe trained on disjoint clear-context examples. Calibrate both on clear-sense positives and negatives; test cross-template generalization. Use separate diagnostic branches or cached intermediate states so measurement itself does not insert text into the experimental history.

Hold the full passage and reporting prompt identical across paired trials. Induce initially correct or incorrect readings via brief interventions at predetermined layers/token positions; cease intervention before the clue. Include natural unsteered cases, no-op sham, sign-reversed and norm-matched irrelevant directions, and balanced initial sense directions. Track the intervention's effect on the cache and subsequent trajectory. Compare interventions to reproduce the same state by distinct means; investigate unwanted persistence.

At pre-clue and post-clue boundaries record probe scores, sense margin, next-token distribution and clue surprisal. Define revision from independently measured initial and final states with predeclared confidence thresholds; include an ambiguous/unqualified category and report its frequency. Verify final interpretation with multiple comprehension items and equivalence/margin tests for confidence and accuracy. Preserve results for every assigned trial, including initial induction or final comprehension failures.

After the clue, branch the computation into comprehension-only, report (e.g., 'Did your initial interpretation change or stay the same?') and neutral continuation conditions. Randomize label mapping and wording across templates; keep mapping balanced within pairs. The model receives no assignment, probe score or truth label. Collect forced-choice log probabilities alongside sampled outputs and optional free-text reports of abruptness. Calibrate that the model can understand these questions on explicit, independently known changes, including uncertainty options.

## Measurement and causal specificity

Primary estimand: held-out paired discrimination of verified revision versus confirmation, accounting for differences in report baselines across items. Report balanced accuracy (chance 50%), AUROC (chance 0.5), paired report-log-odds contrast and uncertainty intervals clustered by ambiguity family; report denominators and coverage. Use assignment-based analysis alongside verified-state analysis, as conditioning on successful manipulation can induce selection bias. Set the core practical effect size and planned sample size using development variance and projected interval width; never choose these after confirmation.

Secondary: relationship between reported abruptness and size/timing of revision; compare candidate representation models against controls based on surprisal, final confidence and semantic content. Fit any nuisance models and probes on development data. Preserve paired data and correct for multiplicity in exploratory layer/feature searches.

Locate activity at the disambiguation event before any report query. Compare revision/confirmation across semantic families, screen sparse autoencoder features or learned directions using held-out development folds, and test candidate effects by intervention before the report. Prefer causal contrasts that preserve final meaning and do not simply stimulate the report's lexical category.

Check causal bypass: test cases in which assignment and verified revision disagree, with adequate overlap across interventions. Use distinct intervention routes, counterbalanced report words, irrelevant feature controls, and report-free continuation branches. Try suppression of candidate activity and complementary restoration on matched histories. An effect that changes the report while leaving independently measured revision unchanged can identify a reporting mechanism, but does not establish access to revision. Directly changing an intervention marker must not suffice. Earlier-state information may remain in the cache, so isolate/report persistence and retrieval where possible. A causal claim must survive the strongest feasible alternative explanation; acknowledge residual ambiguity.

## Milestones and interpretations

1. Qualification: calibrated independent readouts can distinguish known meanings; sham is neutral; scoring catches deliberate corruption.
2. Manipulation: same text supports two demonstrably distinct histories and converges with sufficiently similar final comprehension. If not, change intervention or stimuli on development only.
3. Report pilot: test whether report discrimination follows verified history. Confirm lexical mapping robustness, calibration and no-report comparison.
4. Mechanism: find a reproducible candidate, challenge direct paths, test mediation/ablation and confidence/surprisal controls.
5. Confirmation: freeze dataset, protocol, metrics, thresholds, code and analysis before unsealing. Evaluate once, then replicate on another family if the result supports investment.

Positive discrimination alone supports history-sensitive reporting. Robust intervention-specific effects with qualified controls strengthen causal access claims. A well-powered null after successful manipulation and report-task qualification supports a bounded negative result. A failed manipulation, weak probe, low report comprehension or wide interval is inconclusive and must be reported as such.

## Technical starting point

Hugging Face Transformers + PyTorch hooks, with short contexts and deterministic baseline inference. Start with Qwen2.5-1.5B-Instruct or Gemma 3 4B IT; use matching Gemma Scope 2 autoencoders when appropriate. Record exact revisions and use full/bfloat16 precision where feasible; any quantized pilot must requalify its readouts. OLMo 2 7B permits comparisons across documented post-training stages. Estimate storage and runtime from a small local pilot before scaling. At the proposal stage, no implementation or experiment had yet been executed.

## Operational update (2026-11-28)

The [full-text novelty challenge](novelty-challenge.md) narrows the primary causal claim to access to a revision event or retained trace, tested against retrieval of the initial state and injection cues. The [P4 development protocol](pilot-protocol-v1.md) specifies the first technical experiment, which measures same-text sense trajectories with report-free representations and comprehension branches. This protocol governs the development run. The report and confirmation provisions above remain proposals.
