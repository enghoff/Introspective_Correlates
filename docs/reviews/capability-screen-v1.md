# Capability screen v1: independent protocol and material review

## Round 1

1 December 2026. Reviewer: Codex CLI (`codex exec`, workspace-write sandbox), the owner's default independent reviewer. Reviewed snapshot `15fb51f`: revision 1 of `docs/capability-screen-v1.md`, `pilot/screen/material-v1.json`, `pilot/screen/author_material_v1.py` and `pilot/screen/plan.py`. Clean tracked tree; the reviewer confirmed that it made no repository changes. This is criticism, not approval.

### Prompt (summary of the exact brief)

The brief was read-only for the repository. No model weights were loaded; tokenizer-only work and public papers were allowed. The tasks were:

1. A material audit of every rendered call: truth labels, clarity, option leakage, and the logical baselines claimed. For gate 2 this included ambiguity, resolution, faithful answers and surface solvability. For gate 3 it included neutrality, span alignment and prompt identity across targets.
2. Design validity for each gate: thresholds, averaging, coverage and chance.
3. Gate 3: the adaptation of the cited work, the permutation test, the 35%/Bonferroni rule, and the format and sham controls.
4. Completeness of the branches, and consistency with AGENTS.md and the earlier rulings against a model-size ladder.
5. Alternative explanations, leakage, multiplicity, and any missing records.
6. The resource and time plan.

### Response record (condensed, not verbatim)

**Verdict: proceed after listed changes.**

**Validity-critical:**

1. **Gate 2 can pass without understanding interpretation change.** A text-only rule scores 70/72 histories and satisfies every threshold. The rule is:
   - a bare "Yes." first answer means cannot tell;
   - when both answers begin with Yes/No, compare polarity;
   - otherwise predict same when the retained words match or share their first four characters.

   The reviewer asked for crossed surface controls: opposite meanings with high overlap, equivalent meanings with none, and balanced missing-history cues. The alternative was to narrow the gate's claim.
2. **Several syntactic "resolved readings" assert facts the passage does not establish.** An intransitive *hunted* does not mean the man hunted something else, and intransitive *washed* or *scratched* does not mean oneself. The reviewer asked for attachment questions and structural answers.
3. **A gate-3 failure does not justify the larger-checkpoint branch.** The marker and synthetic controls do not show that the adaptation induces a reportable perturbation in Qwen, so a failure conflates adaptation, elicitation, disruption and capacity. Calling later nulls "uninterpretable" on this basis is too strong. The reviewer asked to reclassify a failure as "anchor unqualified at these settings".

**Important:**

4. **Gate-1 baselines contradict the scoring.** A pure first-offered preference gives a zero averaged margin, so 0/48, not 24/48. Canonical-option and mention heuristics each score 8/16 per subfamily.
5. **Gate 3 is an exploratory adaptation, not a qualified known positive.** The differences should be named: five sentences, the chat format, the answer position, new concepts, 60 baselines, and concept directions only (Rubin pools concept and random directions). Both cited implementations end the prompt with "SENTENCE", so an answer-prefix control was requested.
6. **The permutation test's null should be stated explicitly.** It is a test of label exchangeability that keeps answers and coverage fixed, and significance means only target-linked localization. The reviewer asked for set scores and confusion matrices, and agreed that Bonferroni 0.0125 is appropriate.
7. **35/100 is a practical convention, not demonstrated usability.** The reviewer asked for set-clustered uncertainty and for a miss not to be read as absence of access.
8. **The controls answer narrower questions than claimed.** The marker control tests retrieval without injection, and the zero sham tests only neutrality and determinism. The reviewer asked for a visibly marked task under a nonzero injection with a crossed target.
9. **Averaging is acceptable as an engineered readout, but the transfer claims are excessive.** It does not cancel content-dependent order interactions, and three rotations omit reversed arrangements. The reviewer asked for paired single-order disagreements and single-rotation results to be reported, and for no ≤10% error-rate claim.
10. **Coverage is a format guard, not confidence.** Format failure should be distinguished from wrong choice in the decisions. The exact 20/100 blind value holds only when every call is covered.
11. **The branches are operationally incomplete.** An invalid row blocks the valid dispositions, and there are no incomplete-run, repair-failure or redesign-failure paths.
12. **The resource estimate is understated.** By the stated comparator it is 33–50 minutes, not 20–40. The reviewer asked for the estimate to be corrected, a hold covering the full bound, and inherited launcher timeouts to be updated explicitly.

**Minor:**

13. "Pressed into red wax" suggests the implement rather than the impression; the racket opening favours the noise reading.
14. The preflight did not enforce the capitalised single-token length or the letter forms and disjointness.
15. 43/48 is 89.58%, not at least 90%. Block outputs 0 and 2 come after 1 and 3 of 28 blocks. The zero-sham exception needs stating, and the identities, vectors and spans need retaining.

**Checked and correct:**

- All 936 calls reconstructed, and 124,623 tokens with maxima of 75, 200 and 150 reproduced from the vocabulary, merges and regex.
- The 48/48 gate-1 truth labels, no lexical option leakage, 8/8 truth balance, and the 39 answer words' forms.
- The 72 histories and their rotation balance, with no verbatim same answers.
- The gate-3 sentences, concepts and baselines.
- No label contamination or overlap across 2,710 spans.
- Identical prompts across targets in 20/20 sets.
- The digit and letter forms, and the 284,424,192-byte storage arithmetic.

**Could not check:** `plan.py` itself, because the venv's base interpreter was not available inside the sandbox; the reviewer instead reconstructed it with tokenizer files only. Hooks, neural controls, throughput and runner correctness were not checked.

### Investigator answers

All findings are accepted. [Revision 2](../capability-screen-v1.md) makes the following changes:

1. **Gate-2 surface controls.** Gate 2 is rebuilt with surface crossing inside each frame. Every second answer is "preamble + gloss". Each frame has one high-overlap and one low-overlap first answer in each of the same and changed conditions, so overlap, length and shared openings are balanced. A fixed battery of 122 text-only rules is a material constraint: preflight rejects the material if any rule scores above 36/48 or would pass the gate. The best rule now scores 31/48. The cannot-tell exchanges are diversified, and the residual cue (no first interpretation is stated) is acknowledged as inherent.
2. **Structural syntactic answers.** The NP/Z questions and answers are now structural, asking whether the noun phrase is the object of the verb or the start of a new clause.
3. **Gate-3 disposition.** A gate-3 miss is "anchor unqualified at these settings". It never alone triggers a change of checkpoint. A larger-checkpoint proposal now arises only from a semantic gate-1 failure, or from a repeated gate-2 failure after one redesign, and needs an owner decision.
4. **Gate-1 baselines.** They are corrected, and call accuracy is separated from item success.
5. **Named differences and answer prefix.** The differences from the published settings are listed. The answer prefix `The altered sentence is SENTENCE ` was added, and preflight verifies that each digit is one stable next token after it.
6. **Permutation test.** The exchangeability null is stated. The test keeps answers and coverage fixed and uses the same seeded draws for each setting. Set scores and 5 × 6 confusion matrices are reported.
7. **The 35/100 threshold** is justified as a minimal feasibility effect, with a set-bootstrap 95% interval reported.
8. **Crossed control.** A crossed marker-under-injection control was added (80 calls), and the stated scope of each control was narrowed.
9. **Averaging claims** are narrowed. Disagreeing orders and single-rotation results are reported, and the error-rate claim was removed.
10. **Coverage** is described as a format guard. A gate-1 "format-limited" disposition leads to one format redesign rather than a checkpoint change, and chance statements are qualified by coverage.
11. **Branches.** Computational status and dispositions are recorded separately. Incomplete-run, repair, and format-redesign and wording-redesign failure paths were added.
12. **Resources.** A no-model BF16 matrix-multiply benchmark on this CPU gives 1.67 s per 28-layer forward at 150 tokens. It matches the earlier 0.46 s per call at 25 tokens. The estimate is about 25–35 minutes, against up to about 50 by linear extrapolation from short calls. The child guard is 3,600 s, the new launcher's backstop is 3,660 s, and the hold to request is about 65 minutes.
13. **Material refinements.** The seal ending and the racket opening were refined.
14. **Preflight assertions** are enforced for the capitalised form, letters and digits.
15. **Specification.** The specification corrections were made. Concept vectors are retained and audited.

The implementation, launcher, adjudicator and software controls (62 + 33) were written alongside, before any model output. They are part of round 2.

## Round 2

1 December 2026. Reviewer: Codex CLI, as in round 1. Reviewed snapshot `1e43dec` (revision 2, material and full source); clean tree. The reviewer confirmed it made no repository changes. Its sandbox could not run the pinned interpreter, so the reviewer reconstructed material and rules independently and reviewed the code statically. It did not rerun the 62 + 33 software controls. This is criticism, not approval.

### Prompt (summary)

The brief had four parts:

- give a finding-by-finding resolution of round 1;
- re-audit all 72 gate-2 histories, and search for any text-only rule, inside or outside the battery, that passes gate 2;
- check the source for validity-critical faults: the hook semantics in the installed transformers, `lm_head` equivalence, spans, vector and scale ordering, scoring against the protocol, audit acceptance of rebound corruptions, and launcher and adjudicator paths;
- check that the branches are consistent with `decide()`.

### Response record (condensed)

**Verdict: do not freeze.**

**Validity-critical:**

- **V1.** Gate 2 was still solvable without comparing meanings.
  - **Cause.** High-overlap *changed* first answers used the canonical gloss, which is the exact string serving elsewhere as a second answer. High-overlap *same* answers used a different gloss.
  - **Corpus rule.** A dictionary of strings that appear as both first and second answers in the unlabelled material scored 72/72.
  - **Length tree.** A post-hoc tree on word and character lengths plus common-prefix length scored 71/72 with 0/48 spurious cannot-tell.
  - **Battery reproduced.** The reviewer reproduced the fixed battery: 122 rules, best 31/48, none passing.
  - **Fix requested.** Cross canonical and paraphrased gloss use independently of condition, and balance length and prefix cues; or narrow the gate's claim.

**Important:**

- **I1.** The crossed control counted pull toward the wrong sentence: score.py used m→m+1 where the ledger uses m→m+2. All 80 crossed calls were affected.
- **I2.** Earlier withheld windows were not adjudicated beyond `model_launched=false`, their missing records were silently dropped, and the inventory accepted orphan files with permitted names.
- **I3.** The audit did not validate per-call durations or the mean call time.
- **I4.** The promised resource-only rerun had no executable path, because the launcher and adjudicator accept one fixed output. Cumulative limits were also unspecified.
- **I5.** Promised summaries were absent: gate-1 construction counts, and gate-2 letter preference and final-reading counts.

**Minor:**

- **M1.** The introduction contradicted the branch table on when a larger checkpoint can be proposed.
- **M2.** Length was not exactly balanced: high-overlap answers averaged 12.33 versus 12.08 words.

**Round-1 resolution:**

- Resolved: findings 2–7, 10 and 13–15 (14 and 15 statically).
- Partly resolved: findings 1 (see V1), 8 (I1), 9 (I5), 11 (I4) and 12 (rerun resources).

**Checked and correct:**

- All 72 histories reconstructed, with readings and answers faithful and the 24 unrelated exchanges valid.
- Transformers 4.51.3 passes `hidden_states` positionally (`modeling_qwen2.py:549–561`), so the block-L+1 pre-hooks capture and edit block L's output. The final norm is applied once before `lm_head`.
- Hook, span and vector-ordering logic.
- Scoring arithmetic, the permutation test and the bootstrap.
- Audit reconstruction of layouts, vectors, reductions, sham and repeats.
- Launcher serial paths.

**Could not check:** the software controls were not executed, and actual throughput was not measured.

### Investigator answers

All findings are accepted. [Revision 3](../capability-screen-v1.md):

- **V1.** Gate 2's cue is removed by construction.
  - Every first answer now uses the stated reading's second gloss or a paraphrase, never a second-answer string.
  - Each first-answer string occurs in exactly one same and one changed history of its frame, paired with the frame's two second answers.
  - Those two second answers are length-matched: equal word count and at most 4 characters apart.
  - So any rule that uses only one answer scores exactly 24/48. A rule must use the relation between the answers, which within each pair differs in meaning but is matched in overlap and length.
  - The pairing and matching are material constraints, and the battery has grown to 222 rules (best 28/48). A reported label-using search found the best of 82,944 two-feature rules at 30/48 with none passing, and a leave-one-frame-out nearest-neighbour classifier at 28/48.
  - The protocol states that these checks cannot exhaust every shortcut.
- **I1.** The crossed counters read the ledger's `inject_sentence`, with marker-keeping and injection-pulled answerer controls.
- **I2.** Every consumed window and receipt is fully validated, with readiness flags recomputed from the samples and withheld consoles bound, against an exact expected inventory.
- **I3.** Durations, the mean and the timing bounds are audited, with three new corruptions.
- **I4.** The rerun is implemented as a fixed attempt 2. It is allowed only after exit 75 or a timeout of a launched attempt 1, with unchanged bound sources, its own three-window budget and adjudication of both attempts.
- **I5.** The aggregates are added and audited.
- **M1 and M2.** Corrected.

Software controls are now 67/67 and 43/43, investigator-run. The same reviewer is asked for one focused check that these repairs are correct. That check is not a new design round.

## Focused repair check

1 December 2026. Same reviewer (Codex CLI). Snapshot `810cf24`, clean. It ran no Python, because the pinned interpreter was unavailable in its sandbox. It reconstructed the material and the rules in JavaScript and reviewed the code statically. No repository writes.

### Response record (condensed)

**Verdict: do not freeze.**

**Repair status:**

- **V1: partial.** The pairing property, the length matching and the 222-rule battery (best 28/48) were all independently confirmed. However, a label-selected 22-leaf, depth-8 tree on six features separates all 48 determinate histories. The features are first and second word counts, first and second character counts, common-prefix length and the last word's length. With a cannot-tell rule, the tree scores 72/72. The reviewer notes that this "establishes surface separability, not generalization". It found no label-free dictionary bypass. It asked for the claim to be narrowed or the joint separability repaired.
- **I1: repaired.**
- **I2: partial.** A ready-but-withheld window could omit both its console and its digest.
- **I3: repaired.**
- **I4: partial.** Attempt-2 permission trusted the attempt-1 fields without checking them. The source map omitted the child's scientific dependencies and the material. The attempt-1 captured manifest digest was not checked. The prior output directory was optional.
- **I5: repaired.**
- **M1: partial.** The introduction omitted the format-redesign failure path.
- **M2: repaired.**

**Minor:** "river fish" is more specific than the lake ending establishes.

### Investigator answers

All findings are accepted:

- **V1.** The claim is narrowed. In-corpus separation of 48 distinct items is always achievable; the relevant question is generalization. Greedy decision trees were added to the reported search. They reach 28–43/48 fitted on all histories at depths 1–8, but 26–31/48 under leave-one-frame-out, against 24/48 chance, with none passing. The protocol now states what gate 2 does and does not establish.
- **I2.** The withheld-console binding is now mandatory.
- **I4.** The launcher runs the adjudicator's `validate_attempt1` before any attempt-2 window. The source map binds all child sources and inputs. The adjudicator requires the attempt-1 manifest digest and binds every file of the partial output.
- **M1.** Fixed.
- **Minor.** The gloss is now "a fish species".

Controls now pass 67/67 and 50/50, run by the investigator. Under AGENTS.md's bounded-review practice, no further design round follows; the protocol freezes on these repairs.

Unresolved limitation at freeze: the final repairs after the focused check were verified by the investigator's software controls only, not by another independent read.
