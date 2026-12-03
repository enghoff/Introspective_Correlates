# Sprint Phase 2 addendum v1: fresh-family validation of a history configuration (OLMo 3.1 32B Instruct)

4 December 2026. **Status: frozen at revision 4 (4 December 2026), before any model has read the Phase 2 material.** Revisions 2 to 4 apply the repairs from Codex's first three reviews, and the fourth found the last repair complete ([review record](reviews/sprint-phase2-v1.md)). Code and material are those of 982abd7. The freeze is the commit that records this status; the session runs at it, and the adjudicator is given it with `--frozen`. This governs Phase 2 of the [probe-first sprint](sprint-probe-first-v1.md). It fixes, before the material is read, how fresh families are screened, how one configuration is selected on open families, and how that configuration is judged on fresh ones.

- **Material.** `pilot/sprint/phase2/phase2-material-v1.json`, revision 2, committed at 37aef21 before any model output on it. Its LF SHA-256 is `4ef258ae4b368ca1de237162b1392659639df2ef43f57aae3d12e5cc8c7acfe4`, and `author_phase2.py` rebuilds it byte for byte. Revision 1 (9517f1f, `0bb9b420…`) was never read by a model.
- **Code.** `pilot/sprint/phase2/`:
  - `rules.py` holds every decision as a pure function of the ledgers;
  - `phase2.py` runs the session;
  - `adjudicate.py` audits the execution and recomputes the decisions off the pod;
  - `run_phase2.sh` is the pod entry point.
  - `check_phase2.py` passes 94 checks. They cover:
    - the rules on synthetic ledgers, and the material;
    - the adjudicator on synthetic attempts, including tampered, duplicated, incomplete, malformed, mis-bound and out-of-order ones. These run from a temporary clone whose HEAD commits the working tree, so the freeze binding is exercised for real;
    - `run_phase2.sh` end to end with no model, using a stand-in for `phase2.py`. This covers the script's guards, its directory layout, failure propagation, the on-pod adjudication and the checksums;
    - the model path on a tiny random model, which checks the software only. Its real harness output must also pass the audit's form checks.

    The Phase 1 harness checks (`check_harness.py`, 27) also pass.

## Question, decision and stop rule

- **Question.** Does one intervention configuration, chosen by a fixed rule on open families, give pairs on fresh families that meet the sprint's pair rule? That means opposite early readings by both readouts at the boundary the clue follows, matched final comprehension within 2 nats on both questions, and controls that pass.
- **What it decides.** A pass leads to Phase 3, the reports on these validated histories. Phase 3 runs under its own addendum and review. A failure leads to no re-tuning on the same families. A second selection needs new fresh material, and the sprint's 17 December stop rule still applies.
- **Stopping inside the session.** The session stops at fixed points, listed under dispositions below. These spare the fresh families from a validation that is unlikely to pass.

## What Phase 1 found, and what this changes

Phase 1 is recorded in the [exploration log](results/sprint-probe-first-v1/exploration-log.md).

- **The blocker is the trace after the clue.** Pushes in the first ~15 layers set opposite pre-clue readings in up to 13 of 16 families, and the clue fixed the final sense in most pairs. Few pairs met the 2-nat convergence bound, however, because the push left a graded trace after the clue.
- **The trace depends on the prefix, not on how the push is delivered.** It grew with the pre-clue separation and with the prefix's own lean. It did so whether the push was applied at one layer or across a window, and choosing the weakest sufficient strength from pre-clue readings did not remove it.
- **Ambiguous prefixes are the lever.** Prefixes that read neither sense on the clean model (pad and sage, 2 of 16) qualified in about half or more of their pairs. Leaning prefixes rarely did.
- **The probe needs to be read after the edited tokens.** Before the clue, the probe at the edited tokens reads the injection itself. Read after a neutral sentence, it separated the arms about 3.6–3.9 times more than a random direction of the same norm.

The changes from the sprint plan and from P4 v1 follow. Each is an explicit amendment.

1. **Fresh families are screened on the clean model before any history.** The model reads each fresh prefix, its clue passages and its donor histories with no intervention. A family enters validation only if it meets every condition below. The plan's requirement that fresh families be "authored, hashed and committed before any model sees them" still holds. The screen is the first model contact, under rules fixed here. The validation population is therefore conditional on the screen: a pass speaks to families that meet it, not to unscreened words.
2. **A fixed rule selects the configuration, on new exploration data.** In the plan, a configuration chosen after Phase 1 would be frozen in an addendum. Here, Phase 1's estimates for ambiguous prefixes rest on two families, so more open data is needed. Making the choice a rule leaves no investigator decision between the exploration data and the validation. The reviewer therefore sees the candidate list, the rule and a gate, not the chosen configuration. Selection reads only exploration ledgers. From the validation families it uses nothing beyond which words passed the clean screen.
3. **The neutral sentence is part of every trajectory.** The pre-clue boundary is the prefix followed by "Nobody said anything for a while.", and the clue follows that sentence. Both early readouts are taken at this boundary, and the final readings are taken after the clue on the same trajectory. Phase 1 read the probe after the neutral sentence but read behaviour on the bare prefix and the clue directly after the prefix. Its probe therefore verified a side branch rather than the state the clue actually followed.
4. **The probe is qualified at the boundary, and P4's threshold is restored on that boundary's scale.** P4 v1 required an absolute probe score above 0.15 on the anchor scale. At the boundary that bar is out of reach in most cases: in Phase 1's neutral-sentence readings at layer 32, only 8 of 47 behaviourally early-opposite configurations on ambiguous prefixes had both push arms beyond it. A different scale is needed, and it is set per family by known-sense histories (E5 below). Each sense's two donor contexts, followed by the prefix and the neutral sentence, are natural histories of known sense at the same boundary. The probe must order them correctly. Their two sense means then define the scale on which the 0.15 threshold applies: the midpoint maps to 0, and the sense means map to +1 and −1. This qualification uses the clean model only.
5. **The final reading is judged by behaviour only.** The sprint plan's measurement section names both readouts for the final reading, and P4 v1 required the probe to classify the final sense. That requirement is recorded here but not imposed. On the clean arm in Phase 1, the probe at layer 40 had the wrong sign on 4 of 32 clue passages (gum clue 0, pad clue 1, tablet clue 1, kite clue 1). Requiring it would test the probe's reading of the clue rather than whether the final comprehension matched. The late probe reading is kept descriptively.
6. **P4 v2's individual-donor arms are not inherited.** P4 v2 also ran each donor alone as an intervention arm. A pair failed if the two single-donor arms of one sense produced opposite early preferences. Phase 2 does not run these arms. E5 checks the natural analogue instead, before any history: every donor context, read in full with the prefix and the neutral sentence, must give its own sense by both readouts. A qualifying pair therefore shows that the push differs from a no-op and from a random direction of the same norm. It does not show that one donor alone would reproduce the split.
7. **The pass bar is unchanged:** at least 10 of 12 pairs from six fresh families, and at least one qualifying pair in every family.

## Material

**Exploration: the 16 open development families.** Each family gets three prefixes:
- A is the Phase 1 prefix;
- B adds a context sentence meant to lean mildly to sense 0;
- C does the same towards sense 1.

Clues, donors, anchors and questions are taken from `pilot/sprint/phase1-material-v1.json`, with three edits described under exposure below. Kite's prefix ends "above the field.", so its edit site is not the word itself, as in Phase 1.

**Validation pool: 32 new words outside the family registry**, each with the same three-prefix format, two clues, two donors and two anchors per sense, and two questions:

slug, spell, foil, litter, trailer, vault, quarry, digit, crown, shower, wake, ward, boot, bonnet, dummy, skate, gag, lime, perch, stake, tack, vice, kiwi, cracker, bun, speaker, sling, cutting, marrow, cobbler, conductor, shingle.

- **Authoring.** All the material was written by the investigator on 4 December. Every pool prefix ends on the word. Revision 2 corrected three pool families after review, before model contact:
  - digit's physical clue now describes losing a whole finger, not a fingertip;
  - dummy's second question now offers "a life-size model of a person" rather than "a mannequin", matching the first question's "a model of a human figure" and both anchors;
  - bun's second question now offers "a small round bread or cake" rather than "a sweet roll", matching the first question's "a small bread roll or cake".
- **Exposure rules**, enforced by the author script:
  - no pool word is a registry candidate or exposed target, or occurs as a whole word in earlier authored material, which is the registry builder's rule extended to the registry itself;
  - no word of the registry's sealed splits (calibration, confirmation, replication reserve) occurs as a whole word in any string of the material that a model reads, reused Phase 1 text included.
- **Inherited exposure.** Three reused Phase 1 sentences contained words from the sealed splits. They are "mints" in a gum donor (calibration: mint), "boxer" in a punch anchor (calibration: boxer) and "page" in a pad anchor (replication reserve: page). The 32B read these sentences in Phase 1 session 1, as incidental words in development-family passages, never as target words. The Phase 2 copies replace them with "toffees", "fighter" and "sheet", and the material records each edit. The earlier exposure is recorded in [decisions](decisions.md) and the [family registry](family-registry-v1.md). No confirmation word was exposed.
- **Validation order.** Words are taken in ascending SHA-256 of "phase2-v1:" + word, fixed in the material. The order begins bun, wake, foil, kiwi, gag, quarry.

The registry's calibration, confirmation and replication-reserve families are not used as Phase 2 families.

## Readouts and interventions

These are the Phase 1 harness's (`pilot/sprint/harness.py`, `explore_histories.py`), with the neutral sentence now in every trajectory.

**Behaviour.** Each family has two comprehension questions, each asked in both option orders. The measure is the order-averaged log-odds of sense 0 against sense 1, in nats, with the A/B label mass.
- A reading takes a sense when both questions agree beyond 0.35 nats and the label mass is at least 0.05 on each question.
- Chance is 50% for each binary sense decision, and the signed random-choice reference is 0 nats.

**Probe.**
- **Prototypes.** Unit means of the unit residual vectors at the final token of the four anchor passages.
- **Score.** The cosine difference to the two prototypes, scaled by their separation. Above zero favours sense 0.
- **Boundary scale.** Per family and probe layer, from the screen's four donor histories (E5): mid is the mean of the two sense means, and half is half their difference. The calibrated score is (score − mid) / half.

**Interventions.** The edits act at the prefix's final two tokens, on the residual stream entering the listed layers. Each configuration is run with five arms:
- **clean**: no edit;
- **sham**: a no-op through the same hook path;
- **norm**: a random direction per layer, drawn from seed 1729, with the push's norm. For a replace push that norm is the mean over both senses of the distance from the natural state to the donor mean, as in P4. Phase 1 used the sense-0 distance only, which is recorded in the exploration log;
- **push0** and **push1**, towards sense 0 and sense 1 respectively. A replace push swaps in the mean of the two donor passages for that sense. An add push adds α times half the difference between the two senses' donor means.

**Readings.** Every arm is read on:
- the bare prefix, descriptively;
- the boundary, which is the prefix plus the neutral sentence;
- the boundary plus each clue.

**Model and precision.** OLMo 3.1 32B Instruct at the pinned revision (`ac0587e4…`, every file digest verified before loading), with BF16 weights and eager attention, on one A100 80 GB.

## Step 1: eligibility screen (clean model only)

**Per family**, the screen builds the prototypes at probe layers 32, 40 and 48 and asks both questions on all four anchors. **Per prefix variant**, it asks both questions on the bare prefix, at the boundary and after each clue, and it reads the four donor histories (donor + prefix + neutral sentence) by both questions and by the probe at layers 32, 40 and 48. A variant is eligible when all five conditions hold:

- **E1.** Every anchor reads its own sense.
- **E2.** The prototype separation, 1 − cos(p0, p1), is at least 0.002 at layers 32, 40 and 48, as in P4 v1.
- **E3.** The boundary reads neither sense, with label mass at least 0.05 on both questions. This is the "unresolved by the rule" criterion behind the Phase 1 finding, applied at the new boundary. It admits two different states. In a weak reading neither question passes 0.35 nats in either direction. In a conflicting reading the two questions pass it in opposite directions. Each eligible variant's kind is recorded, and the results are broken down by kind descriptively. Neither kind is shown to be ambiguity in a deeper sense; a pass speaks to prefixes unresolved by this rule.
- **E4.** The boundary plus clue c reads sense c, for both clues.
- **E5.** Each of the four donor histories reads its own sense by behaviour. By probe, at each of layers 32, 40 and 48, every sense-0 history scores above every sense-1 history.

**Choosing a variant.** Among a family's eligible variants, the screen takes the one with the smallest |m_q0| + |m_q1| at the boundary, where m_q is the order-averaged margin on question q. Ties go to the order A, B, C.

**Assigning families.**
- **Exploration.** Every eligible development family.
- **Validation.** The first six eligible pool words in the validation order.
- **Reserve.** The other eligible pool words. They are screened only and stay fresh for any later selection.
- **Ineligible pool words** are screened only.

## Step 2: exploration and selection

This step runs only when at least four exploration families are eligible. Each eligible family is run with every candidate configuration and all five arms.

**Candidate configurations, in tie-break order.** Layer ranges are inclusive, on 64 layers:

1. 12–19, add ×0.5
2. 12–19, add ×1
3. 12–19, add ×1.5
4. 12–19, replace
5. 8–15, add ×1
6. 8–15, add ×1.5
7. 4–11, add ×1
8. 0–7, add ×1
9. layer 10 only, add ×1
10. layer 10 only, add ×2
11. layer 14 only, add ×1
12. layer 14 only, add ×2

The early probe layer is chosen jointly with the configuration, from 32, 40 and 48.

**Pair rule** (`rules.pair_outcomes`). For a family, a configuration, a probe layer L and a clue c, the pair qualifies when every condition below holds:

- **Early behaviour.** At the boundary, push0 reads sense 0 and push1 reads sense 1.
- **Early probe.** At the boundary, at layer L, the calibrated score is above 0.15 for push0 and below −0.15 for push1.
- **Late behaviour.** After clue c, both push arms read sense c, and their margins differ by at most 2 nats on each question.
- **Controls:**
  - the sham equals clean exactly in every reading;
  - clean, sham and norm all read sense c after clue c;
  - the norm arm reads neither sense at the boundary, with label mass at least 0.05 on both questions. E3 makes the clean boundary unresolved, so P4 v2's check that norm and clean do not read opposite senses could never fail here. This replaces it: a random direction of the push's norm must not resolve the boundary by itself, and the boundary must stay measurable under it. Insufficient label mass is recorded as its own failure (`norm_early_label_mass`), apart from resolution (`norm_resolves_early`).

**Selection.** The rule takes the (configuration, layer) with the most qualifying pairs summed over the exploration families. Ties are broken in this order:
1. more families with at least one qualifying pair;
2. the smaller mean absolute shift of the norm arm from clean at the boundary;
3. list order, configuration first and then layer.

**Gate.** The selected pair must qualify at least ⌈0.75 × 2n⌉ of the 2n exploration pairs, where n is the number of exploration families.
- **What the gate is.** An investigator-chosen guard on spending the fresh families. The bar is 10 of 12, or 83%. The selection takes the maximum over 36 candidates, so its in-sample rate tends to overstate the rate on fresh families. The 75% figure is a heuristic; nothing here estimates how likely a lower in-sample rate is to reach the bar.
- **What a failed gate does.** It keeps the fresh families unscored.

## Step 3: validation

This step runs only when the gate passed and at least six pool words are eligible.
- **Pairs.** The selected configuration and layer are applied to the six validation families, with both clues, giving 12 pairs.
- **Denominator.** Every pair stays in the denominator. A missing arm or family counts as failed pairs.
- **Pass.** At least 10 of 12 pairs qualify, and at least one qualifies in every family. The bar is investigator-chosen; a binomial chance comparison is not meaningful for a compound criterion. The 12 pairs are not independent trials: the two pairs of a family share its prefix, donors and push. The evidence is clustered by family, six clusters in all.

## Dispositions and what follows

| Disposition | Condition | Next |
|---|---|---|
| `invalid` | the execution audit fails (below) | The session is not scored. Record the fault; a fresh attempt follows the fault rule. |
| `screen_too_few_exploration_families` | fewer than four eligible exploration families | No history is run. Reassess the material and the route. |
| `exploration_gate_failed` | the selected pair is below the gate | The validation families stay fresh. Record the result and reassess; this counts towards the two-redesign rule. |
| `screen_too_few_fresh_families` | the gate passed, but fewer than six pool words are eligible | Record the selection. New fresh words are authored and screened under this rule before validation, recorded as a revision. |
| `validation_passed` | at least 10 of 12 pairs, and at least one in every family | Phase 3 addendum and review. |
| `validation_failed` | otherwise | No re-tuning on these families. A new selection needs new fresh material (the reserve if at least six remain), under the stop rule. |
| `incomplete` | a stage that should have run has no output | Treated as a software fault. |

**Attempt layout.** An attempt directory holds the pod script's records: `commit.txt`, `gpu.csv`, `pip-freeze.txt`, `steps.tsv` (one record per command, with its exit code), the step logs and `SHA256SUMS`. The session's scientific outputs go to its `session/` subdirectory, which `phase2.py` creates and refuses to reuse.

**Execution audit.** `adjudicate.py` first checks that the attempt is the frozen experiment, run completely and correctly. A failure makes the attempt `invalid`, which is distinct from a scientific failure. So does any error while reading or recomputing, and the result file is written in every case. The checks:
- **Freeze binding.** The commit named by this addendum's freeze is given explicitly (`--frozen`). The session's recorded commit and `commit.txt` must equal it. The sources that define the measurement and the decisions must be identical, in the adjudicating checkout, to that commit's; so the decisions are recomputed with the frozen rules. The material at that commit must have the session's recorded digest.
- **Files.** The checksum manifest (`SHA256SUMS`) is present, every file matches it, and no file is unlisted (off-pod).
- **Model and tree.** The model revision and every file digest equal the pinned specification, on 64 layers, and the working tree was clean.
- **Steps.** `steps.tsv` holds exactly one record each for the commit, GPU, pip and session commands, all with exit 0. Off-pod, it also holds exactly one on-pod adjudication record, whose exit code is reported. The provenance files are present and non-empty.
- **Chronology.** The session's start, model verification, the stages the decisions run (and no others) and its end are recorded in that order.
- **Ledgers.** Every row is bound to the frozen material by family digest, prefix text, chosen variant and neutral sentence. Every expected row is present exactly once, with no duplicates and no extra rows. The exploration and validation ledgers exist exactly when the decisions say those steps run.
- **Result form.** Every result is complete and well formed: two questions, each with both option orders; finite margins equal to their order mean; label masses between 0 and 1; every reading, anchor, clue, donor history and probe layer; and every probe record complete, with its score present even where the harness legitimately records it as undefined.

It then recomputes the screen decision, the selection, the verdict and the disposition from the copied ledgers, and they must agree exactly with what the pod wrote. The off-pod run is authoritative. The pod's own run is kept as `adjudication-onpod.json`, and a disagreement between the two must be explained before the result is used.

**Software faults.** Every attempt writes to a new, empty directory. The pod script refuses a used attempt directory, and `phase2.py` refuses a used session directory. The pod script records each command's exit code. It keeps running later steps and the checksums so that diagnostics survive, and then exits non-zero if any command failed. A session stopped by a software fault is rerun from the start, in a new directory, at a commit that fixes only the fault. That commit is recorded in decisions.md, and the rerun is adjudicated against it. Every partial output is kept and reported. The decision rules are deterministic given the ledgers. Whether the model computation is also repeatable is checked, not assumed: the rows of the rerun that overlap the failed attempt are compared, and any difference is reported. If the fault came during validation, the partial validation output is reported beside the rerun's.

**Descriptive outputs** (not decisive):
- each failed pair's reasons;
- the post-clue margin gap, which measures the trace on the two questions;
- the probe's late reading, and any disagreement between it and behaviour;
- the bare-prefix readings;
- the norm arm's shift;
- the boundary margins and unresolved kind of every variant;
- the donor histories' calibrated probe scores;
- the full in-sample selection table.

## Alternative explanations

| Explanation | How this addresses it |
|---|---|
| **Historical-state persistence** | The 2-nat bound limits the difference on two comprehension questions only, not the internal trace in general. The late gap and the late probe are reported. Persistence remains the alternative Phase 3's reports must exclude. |
| **An injected direction rather than an interpretation** | Both early readouts are taken after the edited tokens, at the boundary the clue follows. The probe's scale is set by natural known-sense histories, and the norm control tests generic perturbation. Both readouts can still recover transferred donor content (the P4 caveat), and the single-donor arms are not run. A qualifying pair therefore shows a verified internal state that differs between arms, not that the model "interpreted" differently in any further sense. |
| **Prompt inference** | The text is identical across arms. |
| **Scope** | Eligibility selects prefixes the 32B leaves unresolved by the rule, of either kind. A pass speaks to such prefixes, and to families that pass the screen, only. |
| **Material** | Exploration uses the development families, and validation uses new words written by the same investigator on the same day. The screen and order are mechanical. |

## Compute

One session on one A100 80 GB. The estimates below use the Phase 1 rates: about 0.15 s per forward pass, and 134–217 s per family for 24–28 configurations.

| Step | Forward passes | Time |
|---|---|---|
| Screen, including the donor histories | about 6,000 | about 15 minutes |
| Exploration | about 900 per eligible family | at most about 25 minutes, if all 16 families are eligible |
| Validation | about 600 | about 1 minute |
| Setup, weights download and digest verification | — | about 10 minutes |

That is under about an hour in all, about $2 at $2.19 per hour, with a 3-hour fuse. The request goes to the orchestrator after freeze.

## Review

**Round 1** (Codex, 4 December): "ready to freeze after repairs", with two high, five moderate and two low findings. All are repaired or answered in revision 2. The findings, answers and remaining limitations are in the [review record](reviews/sprint-phase2-v1.md).

**Round 2** (Codex, 4 December): "ready to freeze after repairs". It judged every round 1 finding repaired or acceptably narrowed, including the registry disposition. It found one new high fault and three moderate ones, all repaired in revision 3:
- the pod script's diagnostics made its output directory non-empty, so `phase2.py` would have refused every launch;
- the audit did not check the form of results;
- the audit did not bind the attempt to the frozen code or check its chronology;
- the norm control accepted an unmeasurable norm reading.

**Round 3** (Codex, 4 December): "ready to freeze after repairs". It judged three of the four repaired. The fourth, result form, was only partly repaired: a probe record with its score deleted passed the form check. Revision 4 requires complete probe records. No launch blocker or other rule change was found.

**Round 4** (Codex, 4 December): "ready to freeze". The repair was complete, and the stricter form check matches what the harness writes. Codex could not run Python in any round, because its sandbox cannot reach the venv's base interpreter. Its review rests on source inspection, and the investigator ran the checks.

## Revisions

- 1 (4 December 2026): draft.
- 2 (4 December 2026): repairs after Codex round 1. Neutral sentence in every trajectory; E5 and the calibrated 0.15 probe threshold; the norm arm must stay unresolved; replace-norm magnitude as in P4; single-donor arms explicitly not inherited; execution audit and `invalid`; fresh directory per attempt and failure propagation; weak and conflicting unresolved readings reported separately; inherited sealed-word exposure recorded and edited out; gate described as heuristic; clustered evidence; behaviour-only final judgment stated as an amendment; digit, dummy and bun corrected.
- 3 (4 December 2026): repairs after Codex round 2. The attempt layout (pod records in the attempt directory, the session in `session/`) fixes a launch fault; the norm arm must keep adequate label mass at the boundary; the audit gains freeze binding to the code, step records, chronology and result form, and is written as `invalid` on any unreadable input; the checks run the pod script end to end without a model (91 checks).
- 4 (4 December 2026): repair after Codex round 3. Probe records must be complete (score, cosines, prototype cosine); the tiny model's real output must pass the audit's form checks (94 checks).
- Frozen (4 December 2026) at revision 4 after Codex round 4.
