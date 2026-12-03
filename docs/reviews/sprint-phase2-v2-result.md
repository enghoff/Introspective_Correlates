# Independent result review: sprint Phase 2, attempt 2

4 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions. It reviewed commit `cc465f3` against the execution commit `c1f6edc`. The pinned interpreter would not start in its sandbox, so it reconstructed the screen, the allocation, all 36 candidates and the descriptive statistics in JavaScript from the raw ledgers and the frozen text. It used `rules.py` only to settle the norm-shift averaging and the weak-kind label. Its output is reproduced verbatim below.

Verdict: the gate failed correctly, with zero discrepancies in the decision. There were four moderate findings and one low one, all on wording and descriptive reporting, and all repaired.

## Prompt

```
You are an independent result reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit cc465f3 (clean). Read AGENTS.md for the project's research-conduct rules.

What ran: sprint Phase 2 attempt 2 on allenai/Olmo-3.1-32B-Instruct, one A100 80 GB session at commit c1f6edc, under docs/sprint-phase2-v2.md (frozen at revision 2), which amends docs/sprint-phase2-v1.md (frozen at revision 4). The session re-ran the clean-model eligibility screen, allocated exploration and validation families, ran 12 history configurations x 5 arms on the 5 exploration families, and applied the frozen selection and gate. Its disposition is exploration_gate_failed; validation did not run. Code: pilot/sprint/phase2/ (rules.py, phase2.py, adjudicate.py, compare_screens.py; describe_explore.py was written after the off-pod adjudication and is descriptive only).

The investigator's result record is docs/results/sprint-phase2-v2/README.md, with the auditable files in docs/results/sprint-phase2-v2/attempt2/. Attempt 1 (same frozen v1 rules, stopped at the screen) is docs/results/sprint-phase2-v1/README.md. Phase 1's exploration log, which motivated Phase 2, is docs/results/sprint-probe-first-v1/exploration-log.md. The decision record is the last entries of docs/decisions.md.

Retained raw evidence, outside git:
- D:/ic-data/sprint-s3/ (attempt 2): SHA256SUMS (computed on the pod), steps.tsv, phase2.log, adjudication-onpod.json, adjudication-offpod.json, screen-comparison.json, explore-description.json, and session/ with session.json, screen.jsonl, screen-decision.json, explore.jsonl (300 history-arm rows) and selection.json.
- D:/ic-data/sprint-s2/session/screen.jsonl: attempt 1's screen ledger.
- D:/ic-data/sprint-s3-pod/: setup log, console and pip freeze.

The pinned Python interpreter (D:/ic-data/venv-olmo3) may not start in your sandbox. If it does not, reconstruct independently another way, for example in JavaScript with node, as previous reviewers did. Do not simply import or transliterate the investigator's descriptive script; implement the pair rule and the selection from the frozen addendum's text (v1 revision 4, steps 2 and 3, as amended by v2), using rules.py only to resolve ambiguities in the text, and say where you had to.

Tasks:
1. Gate decision, independently from explore.jsonl and the calibration in screen-decision.json. Recompute, for all 36 candidates (12 configurations x probe layers 32/40/48), the qualifying pairs out of 10, the families with at least one, the mean norm shift and the tie-break order; the selected candidate; the gate (ceil(0.75 x 2n) with n >= 4) and the disposition. Compare with selection.json and the adjudications, and state any discrepancy with its magnitude.
2. Screen repeatability: from the two screen.jsonl files, check that the 192 rows are identical apart from timestamps, and that the allocation (exploration cape A, sage A, tank B, sling A, dummy B; validation kiwi A, gag B, quarry A, cobbler B, crown B, conductor A) follows from attempt 2's screen under the v2 rules.
3. Every quantitative claim in the result README: the failed-condition totals over the 360 candidate pairs; the 120 family x configuration x clue tallies (final sense 118, opposite early readings 72, convergence within 2 nats 38 with median larger gap 3.3, 15 of 72 converging with median 4.0); the separation terciles; the Pearson 0.58 and Spearman 0.65 correlations and the per-family Spearman range 0.62-0.90; the per-family table; the per-family converging counts; the statements about sage, cape, tank, dummy and sling under the 12-19 window; 14 candidates with any qualifying pair; the sham exactness.
4. Interpretation. Are the claims proportionate? In particular:
   - "a failed instrument, not a test of introspection";
   - that the failure is mainly a trade-off between early separation and late convergence, rather than, say, a calibration artefact of the probe, a too-strict or ill-scaled 2-nat bound relative to the boundary margins, or the norm control;
   - "the motivating pattern did not generalise", against what Phase 1's log actually reported;
   - "the trade-off held on new families as well";
   - anything overstated, understated or missing that the addendum requires to be reported.
   Also name the alternative explanations for the gate failure that a route reassessment should weigh (for example the push's trace reaching the clue through cached keys and values at the pushed positions), and say what the evidence here can and cannot distinguish.
5. Validity and provenance. Verify SHA256SUMS against the retained files. Are the execution, timing, adjudication agreement, cost and exposure records (which families are now open, which stay fresh) consistent? Is there anything that should change the reading of the result?

Report: a verdict line; your reconstructed values with any discrepancies; findings ranked by severity with file and line; and anything you could not check, with the reason.
```

## Codex output

**Verdict: the frozen exploration gate failed correctly—2/10 qualifying pairs versus 8/10 required, a shortfall of six pairs. No validation or introspection test occurred. I found no selection discrepancy, but the interpretation needs narrowing, the per-family Spearman range is incorrect, and some required descriptive reporting is missing.**

I reviewed commit `cc465f3` read only. No repository or `D:/ic-data` file was changed. I independently implemented eligibility, pair scoring, selection and descriptive statistics in JavaScript from the frozen addenda. I consulted `rules.py` to resolve the norm-shift averaging convention and the meaning of the residual “weak” category; the latter reveals a prose inconsistency discussed below. I did not import or reproduce the investigator’s descriptive script.

All counts below describe the fixed exploratory census. The compound pair criterion has no meaningful chance rate. The correlations are descriptive associations, with zero as the no-association reference; these data do not supply independent-trial significance tests or population uncertainty intervals.

**Reconstructed selection**

The table covers all 36 candidates. Each layer entry gives **qualifying pairs out of 10 / families represented out of 5**. Norm shift is the mean absolute norm-versus-clean boundary-margin difference, averaged over both questions and five families, in nats. Rank 1 is selected.

| Configuration, frozen list order | Layer 32 | Layer 40 | Layer 48 | Mean norm shift, nats | Ranks: 32, 40, 48 |
|---|---:|---:|---:|---:|---|
| 1. 12–19 add ×0.5 | 1/1 | 1/1 | 1/1 | 0.487500068 | 7, 8, 9 |
| 2. 12–19 add ×1 | 2/1 | 2/1 | 2/1 | 1.225000024 | 1, 2, 3 |
| 3. 12–19 add ×1.5 | 2/1 | 2/1 | 2/1 | 1.550000019 | 4, 5, 6 |
| 4. 12–19 replace | 0/0 | 0/0 | 0/0 | 1.612500033 | 24, 25, 26 |
| 5. 8–15 add ×1 | 0/0 | 0/0 | 0/0 | 1.618750038 | 27, 28, 29 |
| 6. 8–15 add ×1.5 | 1/1 | 1/1 | 0/0 | 2.299999957 | 13, 14, 36 |
| 7. 4–11 add ×1 | 0/0 | 0/0 | 0/0 | 2.275000035 | 33, 34, 35 |
| 8. 0–7 add ×1 | 0/0 | 0/0 | 0/0 | 2.049999977 | 30, 31, 32 |
| 9. Layer 10 add ×1 | 1/1 | 1/1 | 1/1 | 0.625000046 | 10, 11, 12 |
| 10. Layer 10 add ×2 | 0/0 | 0/0 | 0/0 | 1.300000044 | 18, 19, 20 |
| 11. Layer 14 add ×1 | 0/0 | 0/0 | 0/0 | 0.737500032 | 15, 16, 17 |
| 12. Layer 14 add ×2 | 0/0 | 0/0 | 0/0 | 1.418750040 | 21, 22, 23 |

The ranking follows qualifying pairs descending, represented families descending, norm shift ascending, then configuration and layer order.

The selected candidate is **12–19 add ×1, probe layer 32**, with both qualifying pairs in sage. Its unrounded mean norm shift is `1.225000024176552` nats. There are **14/36 candidates with any qualifying pair**.

With \(n=5\ge4\), the gate is \(\lceil0.75\times10\rceil=8\). The selected candidate scores 20%, versus the required 80%, so `exploration_gate_failed` follows. All 36 candidate records—including norm shifts and order fields—match `selection.json` exactly in my reconstruction: **zero discrepancies**. Both adjudications agree on the selection and disposition.

**Screen reconstruction**

Both ledgers contain 192 rows. **192/192 are structurally identical after removing timestamps**, including all numerical values and configuration fields. Maximum numerical difference is zero. The reported **1,344 reading comparisons and zero sense changes** also reproduce.

I recomputed E1–E5, variant selection and donor calibration from attempt 2’s screen. Eligibility classifications and calibration midpoints/half-spans have **zero discrepancies** against `screen-decision.json`.

The eligible pool words, in independently recomputed salted SHA-256 order, are:

`kiwi, gag, quarry, cobbler, crown, conductor, sling, dummy`.

Consequently, v2 assigns:

- **Exploration:** cape A, sage A, tank B, sling A, dummy B.
- **Validation:** kiwi A, gag B, quarry A, cobbler B, crown B, conductor A.

This allocation matches the frozen prediction. Attempt 1 and attempt 2 also have byte-identical pip freezes and the same recorded GPU type and driver.

**README quantitative audit**

The failed-condition totals reproduce exactly:

| Failed condition | Candidate pairs out of 360 |
|---|---:|
| `late_gap` | 246 |
| `early_behaviour` | 144 |
| `early_probe` | 134 |
| `norm_resolves_early` | 84 |
| `late_sense` | 6 |

All other failure categories are zero. Failures overlap, and the three probe-layer candidates repeat the same layer-independent conditions.

Over the **120 family × configuration × clue cells**, I reconstruct:

- Correct final sense in all five arms: **118/120**.
- Opposite early behaviour: **72/120**.
- Both question gaps within 2 nats: **38/120**.
- Median larger post-clue gap: **3.343749985 nats**, correctly reported as 3.3.
- Among early-opposite cells, convergence: **15/72**.
- Median larger gap among all 72 early-opposite cells: **3.999999939 nats**, correctly reported as 4.0.

The separation terciles also reproduce:

| Early separation range, nats | Early opposite | Within 2 nats | Both |
|---|---:|---:|---:|
| 4.40625–9.90625 | 6/40 | 24/40 | 5/40 |
| 9.96875–14.28125 | 28/40 | 13/40 | 9/40 |
| 14.34375–21.09375 | 38/40 | 1/40 | 1/40 |

The README’s rounded ranges are correct.

The per-family counts reproduce exactly:

| Family | Early opposite /24 | Norm unresolved /24 | Probe opposite at some layer /24 | Within 2 nats /24 | Converged among early opposite |
|---|---:|---:|---:|---:|---:|
| cape | 14 | 24 | 24 | 12 | 2/14 |
| dummy | 18 | 14 | 18 | 3 | 1/18 |
| sage | 12 | 20 | 24 | 9 | 4/12 |
| sling | 22 | 16 | 20 | 10 | 8/22 |
| tank | 6 | 18 | 2 | 4 | 0/6 |

Pearson is **0.579525018**, correctly rounded to 0.58. Standard Spearman, using average ranks for ties, is **0.648584827**, still correctly rounded to 0.65. The per-family Spearman values differ from the README:

| Family | Correct Spearman |
|---|---:|
| cape | 0.761990 |
| dummy | 0.798608 |
| sage | 0.767221 |
| sling | 0.906716 |
| tank | 0.582391 |

Thus the range should be **0.58–0.91**, not **0.62–0.90**.

The sham claim is correct: all **60/60 complete clean/sham result dictionaries** match exactly, implying exactness in all **120/120 clue slots**. Those slots are not independent repeatability trials; the harness reuses some clean and sham results.

For the **12–19 additive window**:

- Sage qualifies both clues at ×1 and ×1.5 at all three probe layers.
- Cape qualifies none. Early behaviour fails throughout; at ×1.5 **both** push arms are unresolved, so “one push” is slightly imprecise.
- Tank qualifies none. Early behaviour and the early probe fail throughout, with frequent late-gap failures too.
- Dummy qualifies none. Gap and norm failures are prominent, but ×1.5 also fails early behaviour and probe.
- Sling qualifies clue 0 at ×0.5 at all three layers. At ×1, its behavioural histories converge for both clues, but the norm control rejects both.

Tank’s two probe-opposite clue slots indeed belong to one configuration at one layer.

**Findings ranked by severity**

1. **Moderate—failure attribution and scope are too strong.**  
   [Result README, line 12](/D:/introspective-correlates/docs/results/sprint-phase2-v2/README.md:12), [line 86](/D:/introspective-correlates/docs/results/sprint-phase2-v2/README.md:86); also the latest cause statements in `docs/decisions.md` and `docs/plan.md`.

   Late-gap failure is the largest observed bottleneck: 246/360 candidate pairs fail it, and it is the sole failed condition in 97/360. The positive separation–gap association supports an **operational trade-off under these measurements**.

   It does not identify the mechanism or establish that the 2-nat bound measures the relevant internal persistence. Nor is convergence the only binding requirement. In descriptive counterfactual rescoring, retaining all other frozen conditions:

   | Condition omitted | Best score out of 10 |
   |---|---:|
   | Early probe | 3 |
   | Norm resolution control | 5 |
   | Late-gap bound | 6 |
   | Both early probe and norm resolution control | 5 |

   None reaches 8/10. Thus probe calibration or the norm control alone cannot explain away the failure; conversely, removing convergence alone would not pass the gate.

   “A failed instrument, not a test of introspection” is proportionate **if it means failed history-instrument qualification**. It should not imply a demonstrated broken probe. The assertion that these pushes “cannot give two verified opposite early readings that then converge” is too absolute: qualifying examples exist. The supported statement is that **none supplied enough qualifying pairs across these five exploration families**.

2. **Moderate—the unresolved-kind distinction is incompletely reported, and its prose definition conflicts with implementation.**  
   [Frozen v1, line 101](/D:/introspective-correlates/docs/sprint-phase2-v1.md:101), [rules.py, line 42](/D:/introspective-correlates/pilot/sprint/phase2/rules.py:42), [required descriptive outputs, line 187](/D:/introspective-correlates/docs/sprint-phase2-v1.md:187).

   The text describes “weak” as neither question exceeding 0.35 nats. The frozen code instead labels **every non-conflicting unresolved reading** weak. Tank B has boundary margins **−0.3125 and +5.25 nats**; sling A has **+6.25 and approximately zero nats**. Neither is weak under the literal prose definition. They do satisfy the primary E3 condition that the joint behaviour rule assigns neither sense.

   I used that primary E3 condition and the frozen code’s subtype convention, rather than silently excluding these families. This is a specification/reporting ambiguity, not a newly discovered execution deviation.

   The required results-by-kind breakdown is absent from the result summary and descriptive analysis. Under the implemented categories:

   | Kind | Families | Early opposite | Within 2 nats | Both |
   |---|---|---:|---:|---:|
   | Conflicting | cape, dummy, sage | 44/72 | 24/72 | 7/72 |
   | Residual “weak” | sling, tank | 28/48 | 14/48 | 8/48 |

   No selected exploration prefix has both boundary question margins within ±0.35 nats. That matters when describing these as balanced or ambiguous prefixes.

   The addendum also requires reporting late probe–behaviour disagreement. Raw readings are retained, but the result omits that diagnostic summary. For example, using the probe’s original zero-sign sense convention, late disagreement occurs in **102/598 classified arm/clue readings at layer 32, 69/598 at 40, and 62/598 at 48**. These include repeated control readings and are descriptive, not independent accuracy trials. The applicable late-probe convention should be stated.

3. **Moderate—the Spearman implementation mishandles ties.**  
   [describe_explore.py, line 21](/D:/introspective-correlates/pilot/sprint/phase2/describe_explore.py:21), [Result README, line 16](/D:/introspective-correlates/docs/results/sprint-phase2-v2/README.md:16).

   The script assigns consecutive ordinal ranks to tied values rather than their average. Early separation is necessarily tied across a configuration’s two clues, making the reported statistic depend on tie ordering.

   I reproduce its ordinal-ranking values: pooled **0.650934**, tank **0.624348**, sling **0.897391**. Standard Spearman instead gives pooled **0.648585**, tank **0.582391**, sling **0.906716**. The pooled rounded claim survives; the family range does not. This affects no frozen decision.

4. **Moderate—“did not generalise” needs an explicit comparison qualification.**  
   [Result README, line 52](/D:/introspective-correlates/docs/results/sprint-phase2-v2/README.md:52), [Phase 1 log, line 86](/D:/introspective-correlates/docs/results/sprint-probe-first-v1/exploration-log.md:86).

   The README accurately quotes Phase 1’s specific finding: the 12–19 additive settings qualified all four pad/sage pairs under that re-analysis. The broader Phase 1 log also warned that no configuration exceeded 5/32 pairs overall and that the eventual validation bar would be hard to meet.

   Phase 2 is not a direct replication of that rule: it changes the behavioural boundary and clue trajectory, calibrates the probe differently, and strengthens the norm criterion. Pad—the other motivating positive family—is excluded by the new screen. Sage reproduces at ×1 and ×1.5, but not ×0.5.

   Therefore, **the high-coverage pattern failed to extend under the amended Phase 2 procedure** is supported. A general refutation of Phase 1’s observation is not.

   “The trade-off held on new families as well” is defensible as an exploratory description of dummy, sling and tank’s new variant. It is not fresh validation. Sling also demonstrates why the norm control deserves separate attention: at ×1 both behavioural pairs meet early-opposite and convergence requirements but fail that control.

5. **Low—today’s retained directory would fail the published adjudication command’s file-set check.**  
   [Result README, line 78](/D:/introspective-correlates/docs/results/sprint-phase2-v2/README.md:78), [adjudicate.py, line 164](/D:/introspective-correlates/pilot/sprint/phase2/adjudicate.py:164).

   All 15 manifest-listed files match their SHA-256 values. However, `screen-comparison.json` and `explore-description.json` now sit inside the attempt directory without manifest entries. The frozen audit rejects unlisted files, except its explicit off-pod-adjudication exemption.

   Consequently, a rerun against the **current augmented directory** would report `SHA256SUMS failed`. This does not contradict the historical adjudication before those derived files were added, or undermine the matching raw hashes. It does make the documented reproduction command misleading without explaining the original versus augmented file sets.

**Interpretation and route reassessment**

The evidence distinguishes reliable categorical recovery of the clue’s sense from failure to match graded answer margins. It does **not** distinguish among:

- Persistent semantic history and direct persistence of transferred donor content.
- The pushed positions influencing later tokens through their keys and values, versus persistence mediated through subsequent representations. The harness uses `use_cache=False`; there is no demonstrated stale-cache bug. Full-sequence attention still provides the equivalent route through intervention-altered keys and values.
- A valid semantic probe and a donor/anchor-dependent calibration that transfers imperfectly to intervention states.
- A meaningful comprehension-equivalence requirement and an overly strict or poorly scaled 2-nat log-odds bound. For scale, median absolute late push-arm margin is **10.96875 nats over 480 question margins**; the study does not calibrate what residual gap is tolerable for the eventual report question.
- Genuine unresolved interpretation and question disagreement or one strongly committed question paired with a weak one.
- Semantic intervention specificity and generic perturbation sensitivity. One seeded random-direction control does not characterize all irrelevant directions.
- Revision-specific processing and effects of confidence, option wording/order, the neutral sentence, or clue surprisal.

These alternatives require different interventions or calibration evidence. The present association and rejection counts cannot adjudicate among them. A 2-nat pass would also constrain only the two measured questions, not establish erasure of internal history.

**Validity, provenance and limits**

I independently verified:

- **15/15 manifest hashes**, with zero mismatches.
- **14/14 retained repository companion files** against their external counterparts, byte for byte.
- Frozen measurement/decision sources and material unchanged relative to `c1f6edc`.
- The LF material hash `4ef258ae…c7acfe4`; the distinct canonical-object digest `314295cb…029addc7` matches `session.json`.
- **192 unique screen rows and 300 unique history-arm rows**, with family/prefix/variant/neutral-sentence bindings intact.
- Complete inspected numerical records: **5,088 question-answer records and 8,928 probe values/records**, with zero detected form/binding errors and zero discrepancy between stored margins and their order means.
- All **21 recorded model-file digests** against the pinned specification.
- Consistent chronology: session start 21:13:29Z, model verification 21:14:15Z, screen completion 21:30:06Z, exploration/end 21:41:25Z; all five recorded steps exit zero. No validation ledger exists.
- On-/off-pod substantive adjudication agreement. Their expected metadata difference is `onpod_adjudication_exit`: null on pod, `["0"]` off pod.

The recorded rental interval is **0.6125 hours**, costing **$1.341375 at $2.19/hour**. The rounded $1.34 and cumulative approximately $7.91 are consistent with the preceding recorded costs and remain below the authorized $40 sprint cap.

Sling and dummy are now open development families. The six validation families remain **fresh for intervention/history evaluation**, although their clean screens have been run twice. They are not wholly unseen material. No validation history or registry confirmation result was exposed by this attempt.

I could not independently verify provider billing, actual pod creation/termination, or the original weight bytes from these retained artifacts; those claims rest on the execution records and reported digest verification. I did not rerun GPU inference or the Python adjudicator. The pinned Python failed because its base Windows interpreter was unavailable, and the adjudicator’s normal entry point writes an output file, contrary to this review’s read-only scope. Independent JavaScript reconstruction supplied the numerical and integrity checks above.
## Investigator's answers

All five findings are accepted. The investigator reproduced every value Codex reports with the extended `describe_explore.py` before repairing anything:
- the per-family Spearman values with average ranks;
- the best scores with conditions omitted (3, 5, 6 and 5);
- the breakdown by kind;
- the late-probe disagreements (102, 69 and 62 of 598).

No frozen decision changes.

1. **Attribution and scope (moderate).** Repaired. The result now calls convergence the largest bottleneck, not the only one. It reports the best scores with each condition omitted, and describes the trade-off as operational under these measurements, not an identified mechanism. "Failed instrument" now reads as a failed qualification of the history instrument. The result says nothing shows a broken readout, and that qualifying pairs exist but were too few on these five families. The cause statements in decisions.md and plan.md are narrowed to match. The alternative explanations Codex lists are recorded in the result and carried into the route reassessment.
2. **Unresolved kind and late probe (moderate).** Repaired. The result now has:
   - the breakdown by kind under the frozen code's labels;
   - the inconsistency between the addendum's prose definition of "weak" and the code's, recorded as a harmless deviation because the kind decides nothing;
   - the fact that no exploration family has both boundary questions within ±0.35 nats;
   - the late probe's disagreement with behaviour at each layer, with its sign convention stated.

   `describe_explore.py` now also lists each failed pair's reasons. Every descriptive output the addendum names is therefore present in the session files or the derived breakdown.
3. **Spearman ties (moderate).** Repaired. `describe_explore.spearman` now uses average ranks, and the result gives 0.58–0.91 within families and notes the correction. The pooled 0.65 is unchanged.
4. **"Did not generalise" (moderate).** Repaired. The result now says the high-coverage pattern did not extend under the amended Phase 2 procedure. It lists the procedural differences from Phase 1, says that pad was excluded and that sage reproduced at ×1 and ×1.5 but not ×0.5, and that sling's norm control rejected its two converged pairs at ×1. "The trade-off held on new families" is labelled an exploratory description, not a validation.
5. **Derived files in the attempt directory (low).** Repaired. The screen comparison and the descriptive breakdown moved to `D:/ic-data/sprint-s3-derived/` and, in the repository, to `docs/results/sprint-phase2-v2/derived/`. A rerun of the off-pod adjudication on the restored attempt directory then exited 0 and reproduced `adjudication-offpod.json` byte for byte. The documented commands now write outside the attempt directory.

Codex's note that the six validation families have had their clean screens read twice is added to the result. They stay fresh for history evaluation but are not wholly unseen.
