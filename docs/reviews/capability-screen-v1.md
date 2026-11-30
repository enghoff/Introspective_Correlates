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
