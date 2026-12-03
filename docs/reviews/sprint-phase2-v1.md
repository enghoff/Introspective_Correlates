# Review: sprint Phase 2 addendum v1

Focused pre-freeze review of [sprint-phase2-v1.md](../sprint-phase2-v1.md), its code (`pilot/sprint/phase2/`) and its material, by Codex CLI (the project's default reviewer).

## Attempt 1 (19:16Z on 3 December 2026; 4 December local time): did not run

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

## Attempt 2 (19:27Z on 3 December 2026; 4 December local time): round 1 output, verbatim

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

## Round 2 (19:44-19:55Z on 3 December 2026; 4 December local time): focused check of revision 2

`codex exec` on draft revision 2 (code 37aef21, documents 5790105), exit code 0. Verdict: ready to freeze after repairs.

### Prompt

````text
You are an independent reviewer for a research repository at d:/introspective-correlates (read AGENTS.md first). Do not modify any tracked file; write nothing except your answer.

This is round 2: a focused check, before freeze, that the repairs to the sprint Phase 2 addendum are correct and complete. Your round 1 findings, verbatim, and the investigator's answer to each are in docs/reviews/sprint-phase2-v1.md. Revision 1 was commit 79bb406; the repairs are commits 37aef21 (code and material) and 5790105 (documents). `git diff 79bb406 5790105` shows everything that changed.

Read:
- docs/reviews/sprint-phase2-v1.md (your findings and the answers)
- docs/sprint-phase2-v1.md (addendum, draft revision 2)
- pilot/sprint/phase2/rules.py, phase2.py, adjudicate.py, run_phase2.sh, check_phase2.py, author_phase2.py, phase2-material-v1.json
- pilot/sprint/explore_histories.py (family_rows with bridge=True; arms) and pilot/sprint/harness.py
- docs/decisions.md (last two entries), docs/family-registry-v1.md (Retirements), docs/results/sprint-probe-first-v1/exploration-log.md (last entry)

No model has read the Phase 2 material yet. The investigator reports 75 passing checks in check_phase2.py and 27 in check_harness.py (run with D:/ic-data/venv-olmo3/Scripts/python.exe; try it if you can, and say whether you could).

Questions:
1. Is each round 1 finding repaired, or answered acceptably where the investigator narrowed a claim instead? Say which, per finding.
2. Did the repairs introduce new faults? In particular:
   - Do the bridge trajectory's readings (preN, postN0, postN1) and the screen's boundary, post and donor-history readings measure the states the addendum says, with the neutral sentence present before every clue?
   - Is E5's calibration (mid, half per layer from the four donor histories) computed and applied consistently in eligibility, pair_outcomes, selection and verdict? Can half be non-positive for an eligible family? Can calibration from validation families leak into selection?
   - Is norm_resolves_early a sound control given E3, and is the replace-norm magnitude now P4's?
   - Can the execution audit wrongly accept an incomplete or mis-bound session, or wrongly reject a valid one (for example through the SHA256SUMS listing, adjudication files written after the checksums, CRLF/LF differences in the material at the recorded commit, or the model digest comparison)?
   - Does run_phase2.sh propagate failure correctly while keeping diagnostics?
3. Is the registry disposition of the inherited sealed-word exposure (mint, boxer, page retired to development; builder output unedited) consistent with docs/family-registry-v1.md's own rules?
4. Anything else that must change before freeze.

Output: findings ranked by severity (high / moderate / low), each with the file and line or section, the concrete failure, and the repair you recommend. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
````

### Output, verbatim

````text
**Ready only after repairs.** The measurement-path repairs are substantially correct, but the wrapper currently prevents every launch, and the execution audit still accepts some incomplete or mis-bound records. These findings are from source inspection; I could not execute Python checks.

1. **High — The wrapper makes its own output directory unacceptable to Phase 2.**  
   **Files:** [run_phase2.sh:20](/D:/introspective-correlates/pilot/sprint/phase2/run_phase2.sh:20), [phase2.py:113](/D:/introspective-correlates/pilot/sprint/phase2/phase2.py:113).  
   Before calling `phase2.py`, the wrapper creates `commit.txt`, `gpu.csv`, `pip-freeze.txt`, `steps.tsv` and, through redirection, `phase2.log` inside `OUT`. Phase 2 then refuses that non-empty directory. Every normal wrapper invocation therefore stops before model verification or screening.

   **Repair:** Establish one attempt-directory contract shared by both programs. For example, keep wrapper diagnostics in the attempt root and give Phase 2 a new child directory. Preserve refusal to reuse scientific output. Add a model-free wrapper execution check; `bash -n` cannot detect this integration fault.

2. **Moderate — Coverage checks count rows without establishing complete measurements.**  
   **Files:** [adjudicate.py:68](/D:/introspective-correlates/pilot/sprint/phase2/adjudicate.py:68), [rules.py:30](/D:/introspective-correlates/pilot/sprint/phase2/rules.py:30).  
   The audit validates row keys and metadata, but not result shapes. A ledger containing only one comprehension question per reading can still satisfy `sense`, eligibility, convergence and verdict after its decision files are recomputed. Deleting the descriptive `pre` reading from every history arm also escapes the audit. Thus complete row coverage does not establish execution of the specified measurements.

   Some malformed or missing artifacts instead raise exceptions during reduction or loading, bypassing the promised `invalid` adjudication artifact.

   **Repair:** Validate result schemas before reduction: exactly two questions and option orders, expected anchors/donors/clues, all required readings and probe layers, finite numeric values and valid masses. Convert malformed or missing inputs into explicit audit failures. Add corruptions that preserve row keys while dropping measurements.

3. **Moderate — The audit does not bind execution to the frozen code or establish stage chronology.**  
   **File:** [adjudicate.py:118](/D:/introspective-correlates/pilot/sprint/phase2/adjudicate.py:118), execution/session checks.  
   `git show` retrieves only the material. The adjudicator imports its current local implementation and accepts any recorded commit containing matching material. It does not compare that commit with an independently supplied freeze identity or verify the relevant executable sources against it.

   Likewise, any `phase2	0` entry satisfies the exit check, even alongside contradictory duplicate entries. `session["stages"]` and timestamp ordering are not checked. Presence of the expected ledgers establishes stage coverage, not their recorded execution order.

   **Repair:** Supply the expected freeze identity, verify the relevant source identities, require exactly one terminal Phase 2 step record, and validate stage presence and chronological consistency. Keep authorized fault-repair attempts separately bound to their respective commits.

4. **Moderate — An unusable early norm readout passes the new control.**  
   **File:** [rules.py:190](/D:/introspective-correlates/pilot/sprint/phase2/rules.py:190), `norm_resolves_early`.  
   The control is now non-vacuous, but `sense(...) is None` includes insufficient label mass. For example, norm margins `[5, 5]` with mass `0.01` pass this early control, provided later readings pass. E3 excludes that situation for clean prefixes by requiring adequate mass. The norm control therefore conflates unresolved meaning with failure of the measurement.

   **Repair:** Require the norm boundary’s two label masses to meet `MIN_MASS`, in addition to remaining unresolved. Record insufficient mass as a separate control failure.

Round 1 disposition, per finding:

| Finding | Round 2 assessment |
|---|---|
| **1. Different boundaries** | **Repaired.** `preN` is prefix + neutral sentence; `postN0/1` append clues there. Screen boundary, post and donor-history passages use the same construction. |
| **2. Probe qualification/threshold** | **Acceptable for the narrowed operational claim.** E5 supplies boundary qualification and a declared scale. Eligibility, pair scoring, selection and verdict consistently use the chosen variant’s per-layer calibration. For finite, correctly shaped scores, strict separation implies `half > 0`. Selection looks up calibration only for exploration words; I found no validation-calibration leakage into configuration selection. Donor-content decoding remains a stated limitation. |
| **3. Controls** | **Partly repaired, partly acceptably narrowed.** Withdrawal of individual-donor inheritance is explicit; replacement norm now averages both displacement magnitudes, as P4 specifies. The unresolved-norm criterion has the remaining gap in finding 4 above. |
| **4. Adjudication** | **Partly repaired.** Duplicate detection, row binding and stage coverage are materially improved. Findings 2–3 above remain. |
| **5. Recovery/failure propagation** | **Partly repaired.** Python/adjudication failures now set the final non-zero status while diagnostics and checksums continue. The fresh-directory implementation introduces finding 1 above. Initial provenance-command failures are still unchecked; include those in the wrapper’s failure accounting. |
| **6. Conflicting readings** | **Acceptably answered by narrowing.** Weak/conflicting classes are recorded, and deeper ambiguity is no longer claimed. |
| **7. Sealed-word exposure** | **Repaired and consistently dispositioned.** Retiring mint, boxer and page to development while preserving the builder output follows the registry’s explicit retirement rules. No discretionary replacements are claimed. |
| **8. Overstated rationale/convergence** | **Repaired.** The gate is heuristic, evidence is clustered, behaviour-only final judgment is explicit, and the two-nat bound is confined to the specified readout. |
| **9. Material details** | **Repaired.** The digit, dummy and bun edits address the identified mismatches. |

I found no additional defect in the normal `SHA256SUMS` listing/parser combination. The default off-pod adjudication filename is exempted from unlisted-file rejection, so writing it after checksums is supported. Material comparison hashes parsed JSON, so ordinary CRLF/LF differences do not cause rejection. `model_files(..., require_weights=True)` returns the filename-to-digest mapping compared with `SPEC_32B["files"]`; that comparison is consistent.

I tried `D:/ic-data/venv-olmo3/Scripts/python.exe -B`. It failed before running checks with `No Python at ...PythonSoftwareFoundation.Python.3.12...\python.exe`. I therefore could not independently confirm the reported 75 Phase 2 or 27 harness checks. I wrote no files.

ready to freeze after repairs
````

## Investigator's answers to round 2 (4 December 2026)

All four findings were accepted and repaired in revision 3. Codex again could not run Python: the venv's base interpreter, a Microsoft Store Python, is not reachable from its sandbox. The investigator ran the checks: `check_phase2.py` passes 91, up from 75, and `check_harness.py` 27.

1. **The pod script's diagnostics made the session directory non-empty (high). Repaired.** The fault was real: every launch would have stopped before model verification. The attempt directory now holds only the pod script's records (`commit.txt`, `gpu.csv`, `pip-freeze.txt`, `steps.tsv`, logs, `SHA256SUMS`). The session writes to `<attempt>/session`, which `phase2.prepare_out` creates and refuses to reuse. The pod script still refuses a used attempt directory. A new check runs the real `run_phase2.sh` end to end without a model: a shim replaces the session with a synthetic one written through `phase2.prepare_out`, and stands in for `nvidia-smi` and `pip freeze`. The check runs in a temporary clone whose HEAD commits the working tree, and an off-pod adjudication of the resulting attempt must pass. Further checks cover a refused used directory, a failed session step (exit propagated, on-pod adjudication failed, checksums still written) and a failed provenance command. That last case is now recorded in `steps.tsv` like every other command. Codex's remark under round 1 finding 5 about unchecked provenance commands is resolved by this.
2. **Coverage without measurement form (moderate). Repaired.** The audit validates every result before reduction:
   - two questions, each with both option orders;
   - finite margins equal to their order mean, and label masses in [0, 1];
   - every reading (`pre`, `preN`, `postN0`, `postN1`), anchor, clue and donor history;
   - exactly the recorded probe layers, which must equal `probe_layers(64)`.

   Decisions are recomputed only from well-formed ledgers. The whole adjudication runs inside a handler, so unreadable or malformed input yields an `invalid` result file instead of an exception. New checks drop the bare-prefix reading from every history row, and cut every validation reading to one question while rewriting a consistent verdict; both are rejected. A broken ledger line gives an `invalid` result file.
3. **No binding to the frozen code; no chronology (moderate). Repaired.** The adjudicator now requires `--frozen <commit>`:
   - the session's commit and `commit.txt` must equal it;
   - eight source files must be identical, after line-ending normalisation, in the adjudicating checkout and at that commit (`rules.py`, `phase2.py`, `adjudicate.py`, `run_phase2.sh`, `harness.py`, `explore_histories.py`, `olmo_profile.py`, `run_screen_olmo.py`);
   - `steps.tsv` must hold exactly one record each for `commit`, `gpu`, `pip` and `phase2`, all with exit 0. Off-pod it must also hold exactly one `adjudicate-onpod` record, whose exit is reported. Unknown steps are rejected;
   - the session's start, model verification, stages and end must be well formed and nondecreasing, with exactly the stages the decisions run.

   New checks cover another freeze commit, a changed `rules.py`, contradictory step records, a missing provenance file, stages out of order and a missing stage. A fault-repair attempt is adjudicated against its own repair commit, which is recorded in decisions.md.
4. **An unmeasurable norm reading passed (moderate). Repaired.** At the boundary the norm arm must now have label mass ≥ 0.05 on both questions, recorded as `norm_early_label_mass` and kept apart from `norm_resolves_early`. A new rule check covers margins of 5 nats with mass 0.01.

## Round 3 (20:07-20:09Z on 3 December 2026; 4 December local time): narrow check of revision 3

`codex exec` on revision 3 (3555400), exit code 0. Verdict: ready to freeze after repairs.

### Prompt

````text
You are an independent reviewer for a research repository at d:/introspective-correlates (read AGENTS.md first). Do not modify any tracked file; write nothing except your answer.

This is round 3: a narrow check, before freeze, of the repairs to your round 2 findings on the sprint Phase 2 addendum. Your round 2 output, verbatim, and the investigator's answer to each finding are at the end of docs/reviews/sprint-phase2-v1.md. Revision 2 was 37aef21 (code) and 5790105 (documents); revision 3 is commit 3555400. `git diff 5790105 3555400` shows everything that changed.

Read the diff, then as needed:
- pilot/sprint/phase2/run_phase2.sh, phase2.py (prepare_out, main), adjudicate.py, rules.py (pair_outcomes), check_phase2.py (frozen_clone, check_adjudicate, check_wrapper and the shim)
- docs/sprint-phase2-v1.md (revision 3: norm control, attempt layout, execution audit, software faults, review, revisions)

The investigator reports 91 passing checks in check_phase2.py and 27 in check_harness.py, including a model-free end-to-end run of run_phase2.sh in a temporary clone. Python may again be unavailable in your sandbox; say whether you could run anything.

Questions:
1. Is each of the four round 2 findings repaired? Say which, per finding.
2. Did the repairs introduce a new fault that would stop a launch, make the on-pod or off-pod adjudication wrongly fail a valid attempt or wrongly pass an invalid one, or change any scientific rule beyond the norm label-mass control? Consider especially: the attempt/session layout across run_phase2.sh, phase2.py and adjudicate.py; the steps.tsv contract on-pod (before the adjudicate-onpod record exists) and off-pod; the code-identity check across Linux (pod) and Windows (CRLF working tree) checkouts; the chronology check against the order in which phase2.py writes stage times; and whether the check suite's shim or clone could make a check pass that the real pod run would fail.
3. Anything else that must change before freeze. Keep to defects; do not re-open findings already judged repaired unless the new code breaks them.

Output: findings ranked by severity (high / moderate / low), each with the file and line, the concrete failure, and the repair you recommend. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
````

### Output, verbatim

````text
1. **Moderate — Missing probe scores still pass the result-schema audit.**  
   **File:** [adjudicate.py:134](/D:/introspective-correlates/pilot/sprint/phase2/adjudicate.py:134).  
   `score_ok(p.get("score"))` accepts `{}` because the missing key becomes `None`, which is allowed. An incomplete measurement is therefore indistinguishable from an explicitly recorded undefined score.

   Concrete failure: delete `"score"` from every layer of the descriptive `pre` reading in all history arms, including clean and sham, and regenerate checksums. The schema accepts these empty objects; clean/sham equality survives; selection, verdict and saved decisions remain unchanged. Both adjudications can consequently pass an incomplete attempt.

   **Repair:** Require `"score" in p` before validating its value. Preserve explicit `None` where the probe legitimately returns it. Add a corruption check that deletes these keys while retaining layer objects and otherwise consistent artifacts.

Round 2 disposition:

| Finding | Assessment |
|---|---|
| **1. Wrapper makes session directory non-empty** | **Repaired.** Wrapper records occupy the attempt root; Phase 2 creates `session/`; adjudication reads that child. Provenance failures now contribute to wrapper failure. |
| **2. Coverage without complete measurements** | **Partly repaired.** Question counts, option-order counts, readings, layers and malformed-input handling are covered. The missing-score loophole above remains. |
| **3. Frozen-code binding and chronology** | **Repaired for the requested contract.** Explicit freeze identity and normalized source comparison support Linux LF and Windows CRLF checkouts. Required step records are unique; on-pod adjudication correctly permits its own record to be absent. Stage ordering matches when `phase2.py` writes completion times. |
| **4. Unmeasurable norm reading passes** | **Repaired.** Both boundary label masses must meet `MIN_MASS`; insufficient mass has a separate failure reason. |

I found no additional launch blocker or scientific-rule change beyond the declared norm label-mass control. The shim and clone exercise the repaired directory contract, but their synthetic outputs do not close the schema loophole above.

`bash -n pilot/sprint/phase2/run_phase2.sh` passed. Python could not start: the specified venv reports a missing Microsoft Store base interpreter. I could not independently verify the reported 91 Phase 2 or 27 harness checks. I wrote no files.

ready to freeze after repairs
````

## Investigator's answer to round 3 (4 December 2026)

1. **Missing probe scores passed the form check (moderate). Repaired in revision 4.** A history reading's probe record must now be the record the harness writes, with exactly the keys `score`, `cosines` and `prototype_cosine`. The score must be finite or an explicit `None`. The two cosines and the prototype cosine must be finite. A new check deletes every score from the bare-prefix readings of all exploration arms, keeping the decisions consistent; the attempt is rejected. Two further checks run the tiny random model's real screen and sweep output through the audit's form checks, so the form rules cannot reject what the harness actually writes. That is 94 checks; `check_harness.py` still passes 27. Codex could again run only `bash -n`, not Python.

## Round 4 (20:15-20:17Z on 3 December 2026; 4 December local time): narrow check of revision 4

`codex exec` on revision 4 (982abd7), exit code 0. Verdict: ready to freeze.

### Prompt

````text
You are an independent reviewer for a research repository at d:/introspective-correlates (read AGENTS.md first). Do not modify any tracked file; write nothing except your answer.

Round 4: a narrow check, before freeze, of the single repair to your round 3 finding on the sprint Phase 2 addendum (missing probe scores passed the adjudicator's result-form check). Your round 3 output and the investigator's answer are at the end of docs/reviews/sprint-phase2-v1.md. Revision 3 was 3555400; revision 4 is 982abd7. `git diff 3555400 982abd7` shows the whole change.

Questions:
1. Is the round 3 finding repaired?
2. Does the change make the audit reject anything the harness legitimately writes (compare pilot/sprint/harness.py `probe`, pilot/sprint/explore_histories.py `read`, and pilot/sprint/phase2/phase2.py `screen`), or introduce any other fault?

Keep to defects in this change. End with one line: "ready to freeze", "ready to freeze after repairs", or "not ready".
````

### Output, verbatim

````text
1. **Repaired.** `probe_record_ok` requires the `score` key, so deleting it now fails the audit. Explicit `None` remains accepted. The added corruption check targets the round 3 failure.

2. **No new defect found.** `harness.probe` returns exactly `score`, two `cosines`, and `prototype_cosine`; `explore_histories.read` preserves that record. The stricter history check matches this output. `phase2.screen` stores scalar donor scores and still uses the separate scalar validator, so legitimate screen output remains accepted.

Python could not start because the venv’s base interpreter is missing. I therefore could not independently run the reported 94 checks; this assessment rests on source inspection. I wrote no files.

ready to freeze
````

## Disposition

The addendum is frozen at revision 4 (4 December 2026). Codex inspected the source in every round but could not run Python, because its sandbox cannot reach the venv's base interpreter (a Microsoft Store Python). The 94 Phase 2 checks and 27 harness checks were run by the investigator only. This is a recorded limitation, as it was for the screen's controls.

**Unresolved limitations carried into the session:**
- the validation population is conditional on the clean screen;
- single-donor specificity is not tested;
- the gate is heuristic;
- the probe's null and broken controls are not repeated per family;
- the material was written by one investigator on one day;
- the 12 validation pairs are six clusters, not independent trials.
