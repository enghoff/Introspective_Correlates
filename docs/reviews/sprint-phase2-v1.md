# Review: sprint Phase 2 addendum v1

Focused pre-freeze review of [sprint-phase2-v1.md](../sprint-phase2-v1.md), its code (`pilot/sprint/phase2/`) and its material, by Codex CLI (the project's default reviewer).

## Attempt 1 (4 December 2026, 19:16Z): did not run

`codex exec` stopped before reviewing with "You've hit your usage limit ... try again at 12:55 AM" (19:25Z) and exit code 1; no output file was written. The review was retried after the stated reset rather than moved to the fallback reviewer, since the wait was about ten minutes.

## Prompt (both attempts)

```
You are an independent reviewer for a research repository at d:/introspective-correlates (read AGENTS.md first). Do not modify any tracked file; write nothing except your answer.

Review, before freeze, the Phase 2 addendum of a probe-first feasibility sprint on OLMo 3.1 32B Instruct:
- docs/sprint-phase2-v1.md (the addendum under review, draft revision 1, commit 79bb406)
- docs/sprint-probe-first-v1.md (the sprint plan it implements; Phase 2 section)
- docs/results/sprint-probe-first-v1/exploration-log.md (Phase 1 exploration it builds on)
- docs/pilot-protocol-v1.md (P4 v1 pair rule and controls it inherits)
- pilot/sprint/phase2/rules.py, phase2.py, adjudicate.py, run_phase2.sh, check_phase2.py, author_phase2.py and phase2-material-v1.json
- pilot/sprint/harness.py and pilot/sprint/explore_histories.py (the harness it reuses)

No model has read the Phase 2 material yet. Nothing has run on the 32B for Phase 2.

Questions:
1. Is a clean-model eligibility screen (prefix reads neither sense; anchors and clues read correctly) followed by a mechanical selection on open exploration families a sound replacement for the sprint plan's hand-frozen configuration? Does any rule let validation outcomes, or information about the validation families beyond the clean screen, influence selection?
2. Do rules.py and phase2.py implement exactly what the addendum says (eligibility E1-E4, variant choice, validation order and the first six, the pair rule and controls, selection tie-breaks, the 75% gate, the 10-of-12 bar with a pair in every family, dispositions)? Look for off-by-one, key mismatches, layer-indexing errors between rules.selection_layers and explore_histories.probe_layers, cache effects (clean/sham caching in family_rows), and anything that would make adjudicate.py disagree spuriously or agree wrongly.
3. Are the gate and the bar coherent and justified, and is the decision to judge the final reading by behaviour only (not P4 v1's late probe) defensible as stated?
4. Material: any family whose clues do not clearly support their stated sense, whose questions or options are confusable or leak a sense, whose donors name the word, whose anchors are unclear, whose prefixes cannot be ambiguous, or any sealed registry word or exposure problem the checks miss.
5. Anything that would make a pass misleading (alternative explanations, scope) that the addendum does not state.

Output: findings ranked by severity (high / moderate / low), each with the file and line or the section, the concrete failure, and the repair you recommend. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
```

## Attempt 2 (4 December 2026, 19:27Z): round 1 output, verbatim

`codex exec` (read-only instructions, workspace-write sandbox) on draft revision 1 (79bb406), exit code 0. Verdict: ready to freeze after repairs.

````text
The mechanical selection is a sound replacement **in principle**: configuration selection reads only exploration rows, and I found no path from validation intervention outcomes into that selection. The clean screen defines a conditional validation population; it does not provide an untouched, unscreened generalization test.

By inspection, E1–E4, variant choice, first-six ordering, configuration ranges, tie-breaks, ceiling calculation, 10-of-12 verdict, family coverage and disposition precedence match the addendum. Layers 32/40/48 are present in `explore_histories.probe_layers` and use the same zero-based block-input convention. Clean/sham caching is scoped to each family and uses appropriate keys.

The following issues prevent freeze. This was a read-only source review; I could not rerun the Python checks because the repository venv points to a missing base interpreter.

1. **High — The two early readouts do not verify the same boundary on the trajectory that receives the clue.**  
   **Files:** `pilot/sprint/phase2/rules.py:133–136`; `pilot/sprint/explore_histories.py`, `family_rows`.  
   Behaviour is measured on the bare prefix, the probe on prefix plus the neutral sentence, and final behaviour on prefix plus clue **without** that neutral sentence. Thus the probe verifies a different continuation, not the early state immediately preceding the tested clue. It could detect donor information reconstructed during the neutral continuation even when the bare-prefix state lacks the claimed preference.  
   **Repair:** Make the neutral sentence a common pre-clue suffix in the actual trajectories and measure both early readouts there, with corresponding eligibility checks; alternatively qualify the surrogate branch’s relationship to the actual boundary before treating it as verification.

2. **High — Prototype separation does not qualify the new early probe measurement.**  
   **Files:** `pilot/sprint/phase2/phase2.py:43–59`; `rules.py:135–137`; addendum, “Probe” and E1–E2.  
   E1 tests anchor **behaviour**, while E2 tests only prototype separation. Neither establishes that the probe classifies known senses after the neutral sentence on these families. Moreover, any opposite nonzero scores qualify, however tiny. P4 v1 required an absolute probe score above **0.15 anchor-scale units**; dropping that threshold is another change beyond dropping the late probe, but it is not identified as such.  
   **Repair:** Explicitly declare and justify the threshold change. Before history evaluation, qualify the probe at its actual measurement boundary with independent known-sense passages and null/broken controls under fixed criteria. Keep any resulting validation-family eligibility information out of configuration selection.

3. **Moderate — The stated inheritance of P4 controls is incomplete, and the early norm check becomes vacuous.**  
   **Files:** `docs/pilot-protocol-v1.md`, “Design review disposition”; `rules.py:129–141`; `explore_histories.py`, `arms`.  
   P4’s individual-donor context controls are absent. Also, E3 requires clean behaviour to be unresolved, so norm and clean cannot form the `{0,1}` set that triggers `norm_flips_early`. Consequently, a norm perturbation can induce a strong resolved early preference without failing that check. For replacement, the norm magnitude matches displacement toward donor 0 only, rather than P4’s average displacement toward both donors.  
   **Repair:** Restore the donor checks or explicitly withdraw their inheritance and narrow the specificity claim. Define a meaningful norm criterion for unresolved clean prefixes. Correct or disclose the asymmetric replacement norm.

4. **Moderate — Adjudication can agree on records that do not establish execution of the frozen experiment.**  
   **Files:** `pilot/sprint/phase2/adjudicate.py:37–69`; `rules.py:77–83,113–119`; `check_phase2.py`, `check_adjudicate`.  
   The adjudicator does not check row family hashes, chosen-prefix identity, expected screen coverage, duplicate keys, model identity, stage ordering or terminal exit status. It does not retrieve material/code from the recorded commit despite its docstring’s claim. Missing `SHA256SUMS` is accepted. A history row retaining the expected word/configuration but carrying the wrong family digest is scored normally. Duplicate rows silently overwrite earlier ones. The synthetic adjudication test itself accepts an incomplete screen and only one explored configuration.  
   **Repair:** Add a separate execution/schema audit binding rows to the frozen material, chosen variants, expected stage coverage, model/setup provenance and successful termination. Reject duplicate keys. Require the complete checksum manifest off-pod. Preserve the specified missing-pair failures, but distinguish those scientific failures from an invalid execution.

5. **Moderate — Fault recovery can mix attempts, and the wrapper masks command failures.**  
   **Files:** `pilot/sprint/phase2/phase2.py:83–94`; `harness.py`, `Ledger`; `run_phase2.sh:23–40`; addendum, software-fault reruns.  
   Existing output directories are accepted and ledgers append. Reusing an interrupted directory can combine attempts; dictionary overwrites then select the latest available row per key. Old later-stage files can also survive a rerun that stops earlier. Separately, `step()` ends with `tail`, so its return status does not propagate the Python command’s failure, and the wrapper proceeds to “session done.”  
   **Repair:** Require a new, empty output directory for every attempt, bind attempts explicitly, preserve the failed attempt separately, and propagate command/adjudication failures while still retaining diagnostics and checksums. Treat changed-code rerun determinism as something to verify, not assume.

6. **Moderate — E3 admits diagnostic disagreement as “ambiguous,” without bounding either margin.**  
   **Files:** `pilot/sprint/phase2/rules.py:23–31,66–70`; addendum, E3.  
   Two strongly conflicting question margins pass E3 just as two near-zero margins do. Minimizing their absolute sum chooses the least imbalanced available variant but imposes no upper bound. This can select question-dependent inconsistency rather than weak commitment to either meaning. The phrase “ambiguous by the rule” acknowledges operational scope, but the stronger causal account of prefix ambiguity remains unsupported.  
   **Repair:** Report conflicting-question and weak-margin cases separately and narrow the interpretation accordingly. If actual balance is required, freeze a quantitative criterion before inference and evaluate the revised rule prospectively.

7. **Moderate — Sealed-word exposure is omitted by checking only newly authored sentences.**  
   **Files:** `pilot/sprint/phase2/author_phase2.py`, `new_sentences`; `phase2-material-v1.json:193,302,490`; addendum, “Material.”  
   Reused exploration text contains **mints** (`mint`, calibration), **page** (replication reserve), and **boxer** (calibration). These are inherited Phase 1 exposures, not newly authored Phase 2 sentences, so the author check misses them. The blanket statement that those splits “are not touched” is therefore too strong under the repository’s whole-word exposure rule.  
   **Repair:** Record the inherited incidental exposures and their prior model-contact status, resolve their registry disposition explicitly, and distinguish “not used as target families” from “no sealed word presented.” Scan the complete rendered material when making the latter claim.

8. **Low — The gate rationale and final-convergence language overstate what the criteria establish.**  
   **File:** `docs/sprint-phase2-v1.md`, “Why 75%,” change 4 and “Alternative explanations.”  
   The 75% gate is coherent as an investigator-chosen spending/material guard, but maximization over 36 candidates does not establish that a lower observed rate is “unlikely” to reach 10/12 on fresh families. The six families supply clustered development evidence, not 12 independent trials. Behaviour-only final judgment is defensible for a narrow feasibility decision, but the sprint’s Phase 1 measurement section explicitly mentioned both late readouts. Also, a two-nat bound limits differences on two question margins—not the internal trace generally.  
   **Repair:** Describe the gate as heuristic, identify behaviour-only judgment as an explicit amendment, and say “matched final comprehension under the specified readout.” Preserve late-probe disagreement and other persistence measures descriptively.

9. **Low — A few material details deserve correction before model contact.**  
   **File:** `pilot/sprint/phase2/phase2-material-v1.json`, families `digit`, `dummy`, `bun`.  
   `digit`’s physical clue describes loss of a fingertip rather than a missing digit. `dummy`’s second question narrows “human figure” to “mannequin,” while one anchor is a crash-test dummy. `bun` similarly narrows “bread roll or cake” to “sweet roll”; its current anchors support that narrower sense, but the two definitions differ. These can generate question-dependent screening failures.  
   **Repair:** Align each pair of answer paraphrases and make the missing-digit clue literal. Otherwise, I found no clear reversed clue, target-naming donor, or prefix incapable of supporting both intended senses in the new pool. Supplying both sense options is intrinsic to this readout, not assignment leakage.

ready to freeze after repairs
````

## Investigator's answers (4 December 2026)

Every finding was accepted. The repairs are in code and material revision 2 (37aef21; 75 Phase 2 checks and 27 harness checks pass) and in [addendum revision 2](../sprint-phase2-v1.md). Codex could not run the Python checks, because the repository's venv points to a missing base interpreter; the investigator ran them with `D:/ic-data/venv-olmo3`.

1. **Readouts at different boundaries (high). Repaired.** The neutral sentence is now part of every trajectory. The boundary is prefix + "Nobody said anything for a while.", and both early readouts are taken there. The clue follows that sentence, and the final readings are taken on that trajectory (`explore_histories.family_rows(..., bridge=True)`; readings `preN`, `postN0`, `postN1`). The screen's E3 and E4 move to the same boundary. The bare prefix is read descriptively only.
2. **Probe not qualified at the boundary; threshold dropped (high). Repaired.** New eligibility condition E5: the four donor histories (each donor context + prefix + neutral sentence) are natural histories of known sense at the boundary. Each must read its own sense by behaviour, and by probe every sense-0 history must score above every sense-1 history at each of layers 32, 40 and 48. Their sense means set a per-family, per-layer scale, with the midpoint at 0 and the sense means at ±1. P4's 0.15 threshold applies on that scale. The change of scale is declared and justified in the addendum. At layer 32 in Phase 1's neutral-sentence readings, only 8 of 47 behaviourally early-opposite configurations on ambiguous prefixes had both push arms beyond the raw anchor-scale 0.15. E5 uses the clean model only and decides eligibility, so validation families contribute only their eligibility to selection. Null and broken probe controls are not run per family. The probe's null behaviour was calibrated in Phase 1, and the norm arm is the per-pair null.
3. **Controls (moderate). Repaired or narrowed.**
   - P4 v2's single-donor arms are explicitly not inherited (addendum change 6). E5 checks the natural analogue: each donor context, read in full, gives its own sense at the boundary by both readouts. The specificity claim is narrowed to "differs from a no-op and from a random direction of the same norm".
   - The norm check is no longer vacuous. Because E3 leaves the clean boundary unresolved, the rule now requires the norm arm to read neither sense at the boundary (`norm_resolves_early`).
   - The replace-norm magnitude is now the mean of both senses' distances, as in P4. The Phase 1 asymmetry is recorded in the exploration log. Measured on its ledgers, it changed no Phase 1 pair outcome.
4. **Adjudication completeness (moderate). Repaired.** `adjudicate.py` now runs an execution audit before recomputing decisions. A failed audit gives the disposition `invalid`, which is distinct from a scientific failure. The audit checks:
   - `SHA256SUMS`, required off-pod;
   - the material at the recorded commit, read with `git show`;
   - the model revision and every file digest against `SPEC_32B`;
   - a clean tree and the session step's exit 0;
   - the binding of every row by family digest, prefix, chosen variant and neutral sentence;
   - complete coverage, with duplicates and extra rows rejected;
   - that later-stage ledgers exist exactly when the decisions say those stages run.

   The synthetic tests now cover a complete screen, all twelve configurations, and tampered, duplicated, mis-bound and incomplete sessions.
5. **Fault recovery and exit status (moderate). Repaired.** `phase2.py` refuses a non-empty output directory, so every attempt has its own. `run_phase2.sh` records each step's exit code, still runs the later steps and checksums so that diagnostics are kept, and exits non-zero if any step failed. The on-pod and off-pod adjudications write separate files. The addendum now says that the repeatability of a rerun is checked by comparing overlapping rows, not assumed.
6. **E3 admits conflicting readings (moderate). Answered by narrowing.** Each unresolved boundary is classed as weak or conflicting (`rules.unresolved_kind`), recorded per variant and reported by kind. The addendum now calls the criterion "unresolved by the rule". It states that neither kind is shown to be ambiguity in a deeper sense, and that a pass speaks to prefixes unresolved by this rule. No quantitative balance criterion is added. Adding one now, before any boundary reading exists, would be a design change that the exploration data could not inform. If the results differ by kind, that will be recorded descriptively and evaluated prospectively.
7. **Sealed words in reused text (moderate). Repaired and recorded.**
   - The three inherited sentences were edited in the Phase 2 copies: mints → toffees, boxer → fighter, page → sheet. Each edit is recorded in the material's `source.edits`.
   - The author script now scans every string a model reads.
   - A scan of everything the 32B read in Phase 1 finds these three words and no others, and no confirmation word.
   - Under the registry's whole-word rule, mint and boxer (calibration) and page (replication reserve) are retired to development. This is recorded in [decisions](../decisions.md) and the [registry](../family-registry-v1.md).
   - The addendum now says the sealed families "are not used as Phase 2 families" and that no sealed word occurs in any string the Phase 2 model reads.
8. **Wording (low). Repaired.** The gate is described as an investigator-chosen heuristic guard. Behaviour-only final judgment is listed as an explicit amendment to the sprint plan and to P4 v1. Convergence is restated as matched final comprehension on two questions, and the 2-nat bound is said not to bound the internal trace. The evidence is described as clustered by family, six clusters. The late probe and its disagreements are kept descriptively.
9. **Material (low). Repaired.**
   - digit's clue now reads "He had lost his whole little finger to a circular saw years before."
   - dummy's second question offers "a life-size model of a person", which matches "a model of a human figure".
   - bun's second question offers "a small round bread or cake", which matches "a small bread roll or cake".

**Remaining limitations, recorded:**
- the validation population is conditional on the clean screen;
- single-donor specificity is not tested;
- the gate is heuristic;
- the probe's null and broken controls are not repeated per family;
- the material was written by one investigator on one day.

Round 2, a focused check of the repairs, follows below when run.
