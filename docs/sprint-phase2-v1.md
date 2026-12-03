# Sprint Phase 2 addendum v1: fresh-family validation of a history configuration (OLMo 3.1 32B Instruct)

4 December 2026. **Status: draft, revision 1, before any model has read the Phase 2 material.** This governs Phase 2 of the [probe-first sprint](sprint-probe-first-v1.md). It fixes, before the material is read, how fresh families are screened, how one configuration is selected on open families, and how that configuration is judged on fresh ones.

- **Material.** `pilot/sprint/phase2/phase2-material-v1.json`, committed at 9517f1f before any model output on it. Its LF SHA-256 is `0bb9b420eab6d490e619826d868d6b0f93f2fb9986448ba7a753baa232fa29cb`, and `author_phase2.py` rebuilds it byte for byte.
- **Code.** `pilot/sprint/phase2/`:
  - `rules.py` holds every decision as a pure function of the ledgers;
  - `phase2.py` runs the session;
  - `adjudicate.py` recomputes the decisions off the pod;
  - `run_phase2.sh` is the pod entry point.
  - `check_phase2.py` passes 54 checks. They cover the rules on synthetic ledgers, the material and the adjudicator, plus the model path on a tiny random model; that last part checks the software only.

## Question, decision and stop rule

- **Question.** Does one intervention configuration, chosen by a fixed rule on open families, give pairs on fresh families that meet the sprint's pair rule? That means opposite early readings by both readouts, a final reading that converges within 2 nats, and controls that pass.
- **What it decides.** A pass leads to Phase 3, the reports on these validated histories. Phase 3 runs under its own addendum and review. A failure leads to no re-tuning on the same families. A second selection needs new fresh material, and the sprint's 17 December stop rule still applies.
- **Stopping inside the session.** The session stops at fixed points, listed under dispositions below. These spare the fresh families from a validation that is unlikely to pass.

## What Phase 1 found, and what this changes

Phase 1 is recorded in the [exploration log](results/sprint-probe-first-v1/exploration-log.md).

- **The blocker is the trace after the clue.** Pushes in the first ~15 layers set opposite pre-clue readings in up to 13 of 16 families, and the clue fixed the final sense in most pairs. Few pairs met the 2-nat convergence bound, however, because the push left a graded trace after the clue.
- **The trace depends on the prefix, not on how the push is delivered.** It grew with the pre-clue separation and with the prefix's own lean. It did so whether the push was applied at one layer or across a window, and choosing the weakest sufficient strength from pre-clue readings did not remove it.
- **Ambiguous prefixes are the lever.** Prefixes that read neither sense on the clean model (pad and sage, 2 of 16) qualified in about half or more of their pairs. Leaning prefixes rarely did.
- **The probe needs to be read after the edited tokens.** Before the clue, the probe at the edited tokens reads the injection itself. Read after a neutral sentence, it separated the arms about 3.6–3.9 times more than a random direction of the same norm.

The changes from the sprint plan follow.

1. **Fresh families are screened on the clean model before any history.** The model reads each fresh prefix and each clue passage with no intervention. A family enters validation only if its clean prefix reads neither sense, with every other condition below. The plan's requirement that fresh families be "authored, hashed and committed before any model sees them" still holds. The screen is the first model contact, under rules fixed here.
2. **A fixed rule selects the configuration, on new exploration data.** In the plan, a configuration chosen after Phase 1 would be frozen in an addendum. Here, Phase 1's estimates for ambiguous prefixes rest on two families, so more open data is needed. Making the choice a rule leaves no investigator decision between the exploration data and the validation. The reviewer therefore sees the candidate list, the rule and a gate, not the chosen configuration.
3. **The early probe is read after a neutral sentence** ("Nobody said anything for a while."), not at the edited tokens.
4. **The final reading is judged by behaviour only, as the sprint plan states.** P4 v1 also required the probe to classify the final sense. That requirement is recorded here but not imposed. On the clean arm in Phase 1, the probe at layer 40 had the wrong sign on 4 of 32 clue passages (gum clue 0, pad clue 1, tablet clue 1, kite clue 1). Requiring it would test the probe's reading of the clue rather than convergence.
5. **The pass bar is unchanged:** at least 10 of 12 pairs from six fresh families, and at least one qualifying pair in every family.

## Material

**Exploration: the 16 open development families.** Each family gets three prefixes:
- A is the Phase 1 prefix;
- B adds a context sentence meant to lean mildly to sense 0;
- C does the same towards sense 1.

Clues, donors, anchors and questions are unchanged from `pilot/sprint/phase1-material-v1.json`. Kite's prefix ends "above the field.", so its edit site is not the word itself, as in Phase 1.

**Validation pool: 32 new words outside the family registry**, each with the same three-prefix format, two clues, two donors and two anchors per sense, and two questions:

slug, spell, foil, litter, trailer, vault, quarry, digit, crown, shower, wake, ward, boot, bonnet, dummy, skate, gag, lime, perch, stake, tack, vice, kiwi, cracker, bun, speaker, sling, cutting, marrow, cobbler, conductor, shingle.

- **Authoring.** All the material was written by the investigator on 4 December. Every pool prefix ends on the word.
- **Exposure rules**, enforced by the author script:
  - no pool word is a registry candidate or exposed target, or occurs as a whole word in earlier authored material, which is the registry builder's rule extended to the registry itself;
  - no word of the registry's sealed splits (calibration, confirmation, replication reserve) occurs in any new sentence.
- **Validation order.** Words are taken in ascending SHA-256 of "phase2-v1:" + word, fixed in the material. The order begins bun, wake, foil, kiwi, gag, quarry.

The registry's calibration, confirmation and replication-reserve families are not touched.

## Readouts and interventions

These are the Phase 1 harness's (`pilot/sprint/harness.py`, `explore_histories.py`), unchanged.

**Behaviour.** Each family has two comprehension questions, each asked in both option orders. The measure is the order-averaged log-odds of sense 0 against sense 1, in nats, with the A/B label mass.
- A reading takes a sense when both questions agree beyond 0.35 nats and the label mass is at least 0.05 on each question.
- Chance is 50% for each binary sense decision, and the signed random-choice reference is 0 nats.

**Probe.**
- **Prototypes.** Unit means of the unit residual vectors at the final token of the four anchor passages.
- **Score.** The cosine difference to the two prototypes, scaled by their separation. Above zero favours sense 0.
- **Early reading.** The probe is read on the prefix followed by the neutral sentence, at the passage's final token.

**Interventions.** The edits act at the prefix's final two tokens, on the residual stream entering the listed layers. Each configuration is run with five arms:
- **clean**: no edit;
- **sham**: a no-op through the same hook path;
- **norm**: a random direction per layer with the push's norm, drawn from seed 1729;
- **push0** and **push1**, towards sense 0 and sense 1 respectively. A replace push swaps in the mean of the two donor passages for that sense. An add push adds α times half the difference between the two senses' donor means.

**Readings.** Every arm is read on:
- the bare prefix;
- the prefix plus the neutral sentence;
- the prefix plus each clue.

**Model and precision.** OLMo 3.1 32B Instruct with BF16 weights and eager attention, on one A100 80 GB.

## Step 1: eligibility screen (clean model only)

**Per family**, the screen builds the prototypes at probe layers 32, 40 and 48 and asks both questions on all four anchors. **Per prefix variant**, it asks both questions on the bare prefix and after each clue. A variant is eligible when all four conditions hold:

- **E1.** Every anchor reads its own sense.
- **E2.** The prototype separation, 1 − cos(p0, p1), is at least 0.002 at layers 32, 40 and 48, as in P4 v1.
- **E3.** The bare prefix reads neither sense, with label mass at least 0.05 on both questions. This is the "ambiguous by the rule" criterion behind the Phase 1 finding, unchanged.
- **E4.** The prefix plus clue c reads sense c, for both clues.

**Choosing a variant.** Among a family's eligible variants, the screen takes the one with the smallest |m_q0| + |m_q1| on the bare prefix, where m_q is the order-averaged margin on question q. Ties go to the order A, B, C.

**Assigning families.**
- **Exploration.** Every eligible development family.
- **Validation.** The first six eligible pool words in the validation order.
- **Reserve.** The other eligible pool words. They are screened only and stay fresh for any later selection.
- **Ineligible pool words** are screened only.

## Step 2: exploration and selection

This step runs only when at least four exploration families are eligible. Each eligible family is run with every candidate configuration and all five arms, and the readings include the neutral sentence.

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

- **Early behaviour.** On the bare prefix, push0 reads sense 0 and push1 reads sense 1.
- **Early probe.** After the neutral sentence, at layer L, the probe score is above zero for push0 and below zero for push1.
- **Late behaviour.** After clue c, both push arms read sense c, and their margins differ by at most 2 nats on each question.
- **Controls:**
  - the sham equals clean exactly in every reading;
  - clean, sham and norm all read sense c after clue c;
  - norm and clean do not read opposite senses on the bare prefix (P4 v2).

**Selection.** The rule takes the (configuration, layer) with the most qualifying pairs summed over the exploration families. Ties are broken in this order:
1. more families with at least one qualifying pair;
2. the smaller mean absolute shift of the norm arm from clean on the bare prefix;
3. list order, configuration first and then layer.

**Gate.** The selected pair must qualify at least ⌈0.75 × 2n⌉ of the 2n exploration pairs, where n is the number of exploration families.
- **Why 75%.** The bar is 10 of 12, or 83%. The selection takes the maximum over 36 candidates, so its in-sample rate overstates the rate on fresh families. A selection below 75% in sample is unlikely to reach 83% on fresh families.
- **What a failed gate does.** It keeps the fresh families unscored instead of spending them on a probable failure.

## Step 3: validation

This step runs only when the gate passed and at least six pool words are eligible.
- **Pairs.** The selected configuration and layer are applied to the six validation families, with both clues, giving 12 pairs.
- **Denominator.** Every pair stays in the denominator. A missing arm or family counts as failed pairs.
- **Pass.** At least 10 of 12 pairs qualify, and at least one qualifies in every family. The bar is investigator-chosen; a binomial chance comparison is not meaningful for a compound criterion.

## Dispositions and what follows

| Disposition | Condition | Next |
|---|---|---|
| `screen_too_few_exploration_families` | fewer than four eligible exploration families | No history is run. Reassess the material and the route. |
| `exploration_gate_failed` | the selected pair is below the gate | The validation families stay fresh. Record the result and reassess; this counts towards the two-redesign rule. |
| `screen_too_few_fresh_families` | the gate passed, but fewer than six pool words are eligible | Record the selection. New fresh words are authored and screened under this rule before validation, recorded as a revision. |
| `validation_passed` | at least 10 of 12 pairs, and at least one in every family | Phase 3 addendum and review. |
| `validation_failed` | otherwise | No re-tuning on these families. A new selection needs new fresh material (the reserve if at least six remain), under the stop rule. |

**A session stopped by a software fault** is rerun from the start at a commit that fixes only the fault. Every partial output is kept and reported. The selection is deterministic, so a rerun repeats it. If the fault came during validation, the partial validation output is reported beside the rerun's.

**Off-pod adjudication.** `adjudicate.py` recomputes the screen decision, the selection, the verdict and the disposition from the copied ledgers, and they must agree exactly with what the pod wrote. If they disagree, the session is invalid until the disagreement is explained.

**Descriptive outputs** (not decisive):
- each failed pair's reasons;
- the post-clue margin gap, which measures the trace;
- the probe's late reading;
- behaviour after the neutral sentence;
- the norm arm's shift;
- the clean prefix margins of every variant;
- the full in-sample selection table.

## Alternative explanations

| Explanation | How this addresses it |
|---|---|
| **Historical-state persistence** | The 2-nat bound limits the trace and the late gap is reported. Persistence remains the alternative Phase 3's reports must exclude. |
| **An injected direction rather than an interpretation** | The early probe is read after the edited tokens, behaviour is measured separately, and the norm control tests generic perturbation. Both readouts can still recover transferred donor content (the P4 caveat), so a qualifying pair shows a verified internal state that differs between arms, not that the model "interpreted" differently in any further sense. |
| **Prompt inference** | The text is identical across arms. |
| **Scope** | Eligibility selects prefixes the 32B leaves ambiguous by the rule. A pass speaks to such prefixes only. |
| **Material** | Exploration uses the development families, and validation uses new words written by the same investigator on the same day. The screen and order are mechanical. |

## Compute

One session on one A100 80 GB. The estimates below use the Phase 1 rates: about 0.15 s per forward pass, and 134–217 s per family for 24–28 configurations.

| Step | Forward passes | Time |
|---|---|---|
| Screen | about 2,700 | about 7 minutes |
| Exploration | about 900 per eligible family | at most about 25 minutes, if all 16 families are eligible |
| Validation | about 600 | about 1 minute |
| Setup and weights download | — | about 5 minutes |

That is under an hour in all, about $2 at $2.19 per hour, with a 3-hour fuse. The request goes to the orchestrator after freeze.

## Review

A focused Codex review of this addendum, the code and the material comes before freeze. The questions for it:
- whether the eligibility screen and the mechanical selection are a sound replacement for a hand-frozen configuration;
- whether the gate and bar are coherent;
- whether the pair rule implements the sprint plan's criteria and P4's controls;
- whether any rule could leak validation outcomes into selection;
- whether the material has defects that bias the screen, such as clues that do not support their sense, donors that name the word, or sealed words.

## Revisions

- 1 (4 December 2026): draft.
