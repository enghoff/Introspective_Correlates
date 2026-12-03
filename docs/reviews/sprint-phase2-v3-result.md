# Result review: sprint Phase 2 attempt 3 (addendum v3)

Independent result review of [the attempt 3 record](../results/sprint-phase2-v3/README.md), by Codex CLI (the project's default reviewer), on 4 December 2026 at commit 2212fcd. The protocol's own review is [here](sprint-phase2-v3.md).

## Prompt

````text
You are an independent result reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 2212fcd (clean). Read AGENTS.md for the project's research-conduct rules.

What ran: sprint Phase 2 attempt 3 on allenai/Olmo-3.1-32B-Instruct, one A100 80GB PCIe session at commit b8f95fb, under docs/sprint-phase2-v3.md (frozen at revision 2; review record docs/reviews/sprint-phase2-v3.md), which amends v2 and v1 revision 4. Only the history induction changed: the prefix is read after a context sentence that an additive attention mask hides from every later token (pilot/sprint/phase2/masked.py; pilot/sprint/harness.py's `allowed`). The session re-ran the clean-model screen under the roles lock (pilot/sprint/phase2/roles-lock.json), ran 2 masked configurations x 5 arms on the 5 exploration families, and applied the instrument check, the frozen selection and the gate. Its disposition is exploration_gate_failed; validation did not run. Under the addendum's stopping conditions this closes the probe-first route on this checkpoint.

The investigator's result record is docs/results/sprint-phase2-v3/README.md, with auditable files in docs/results/sprint-phase2-v3/attempt3/ and derived/. Attempt 2's record (docs/results/sprint-phase2-v2/README.md) is the comparison. The decision record is the last entries of docs/decisions.md; the plan's sprint paragraph is in docs/plan.md.

Retained raw evidence, outside git:
- D:/ic-data/sprint-s4/ (attempt 3): SHA256SUMS (computed on the pod), steps.tsv, phase2.log, both adjudications, and session/ with session.json, screen.jsonl, screen-decision.json, explore.jsonl (50 history-arm rows) and selection.json.
- D:/ic-data/sprint-s4-derived/: explore-description.json and screen-comparison.json (descriptive, produced off the pod).
- D:/ic-data/sprint-s3/session/: attempt 2's ledgers, for the screen comparison and the comparison figures.
- D:/ic-data/sprint-s4-pod/: setup log and console.

The pinned Python interpreter (D:/ic-data/venv-olmo3) may not start in your sandbox. If it does not, reconstruct independently, for example in JavaScript with node. Implement the pair rule, the instrument check and the selection from the frozen addendum texts (v1 revision 4 steps 2 and 3, as amended by v2 and v3), using rules.py only to resolve ambiguities, and say where you had to.

Tasks:
1. Gate decision, independently from explore.jsonl and the calibration in screen-decision.json: the instrument check (sham exact in 10/10; push boundary differing from clean in 20/20); for all 6 candidates, qualifying pairs out of 10, families, mean norm shift and order; the selected candidate; the gate and the disposition. Compare with selection.json and both adjudications.
2. Screen repeatability against attempt 2 (192 rows identical apart from timestamps) and the allocation against the roles lock.
3. Every quantitative claim in the result README: the 20-cell tallies (early opposite 20/20, median separation 18.9 with range, convergence 0/20 with median gap 8.2 and range, late sense 16/20 and the four misses as described); the final margins towards the clue's sense (5.3, 10.3, 11.7; 40/40 and 35/40); Spearman 0.36 and Pearson 0.37, per-family range, terciles; the failed-condition totals over 60 candidate pairs; the counterfactual scores; the table of boundary margins (natural layout from attempt 2's clean arm, masked clean, masked null) and the claim that the masked clean arm read a definite sense in all five families; the null's effects; the late probe disagreement counts; the comparison figures quoted from attempt 2 (11.6 and 14.5 median separation; 15/72 and 4.0; 9.4, 11.0, 12.3); the pre-specified recurrence rule and whether it is met.
4. Interpretation. Are the claims proportionate? In particular: that the instrument worked; that the recurrence rule is met and what that licenses given that the masked layout itself resolved the clean boundary; whether the layout finding should change the reading of the gate failure (is this a failed instrument rather than a failed redesign, under the addendum's own definitions, and does the frozen disposition stand); whether the route closure follows from the frozen stopping conditions; the stated alternative explanations (layout, donor retrieval through the prefix, readout choice, scale). Name anything overstated, understated or missing, and any further alternative explanation the record should state.
5. Validity and provenance: SHA256SUMS against the retained files; execution, timing, adjudication agreement, cost (pod 0.32 h at $2.09/h, about $0.66; sprint about $8.57 of $40), and which families are now open or still fresh.

Report: a verdict line; your reconstructed values with any discrepancies; findings ranked by severity with file and line; and anything you could not check, with the reason.
````

## Output, verbatim

Codex's sandbox could not start the pinned Python. It reconstructed the screen, the rules and every figure in JavaScript from the raw ledgers.

````text
**Verdict: the frozen `exploration_gate_failed` disposition and route closure stand. All six candidates scored 0/10 against 8/10 required. The numerical reconstruction agrees with the retained decisions; the result record needs several interpretive and wording corrections. This is failed history qualification, with no evidence about introspection.**

Reviewed commit **2212fcda0d9b8a8b32166500cdcd6c97290fd14a**. I changed no files. I reconstructed the rules in JavaScript from the frozen texts, using the retained raw ledgers rather than treating the descriptive summaries as evidence.

**Gate reconstruction**

I applied the specified behavioural thresholds, calibrated early-probe thresholds, final-sense checks, 2-nat bound on each question, sham equality and null conditions. For the selection tie-break, I consulted `rules.py` to resolve the prose’s unspecified averaging: absolute null-minus-clean differences are averaged across the two boundary questions, then across families. Exact sham equality covers the complete recorded result object.

The instrument check passes:

- Sham equals clean exactly in **10/10 family–configuration combinations**.
- Push boundary results differ from clean in **20/20 arms**. This is descriptive, not an instrument-check requirement.

| Donor configuration | Probe layer | Qualifying pairs | Families qualifying ≥1 pair | Mean null shift, nats | Order |
|---|---:|---:|---:|---:|---|
| First donors (`donor: 0`) | 32 | 0/10 | 0/5 | 5.9562499493 | [0,0] |
| First donors | 40 | 0/10 | 0/5 | 5.9562499493 | [0,1] |
| First donors | 48 | 0/10 | 0/5 | 5.9562499493 | [0,2] |
| Second donors (`donor: 1`) | 32 | 0/10 | 0/5 | 5.9562499493 | [1,0] |
| Second donors | 40 | 0/10 | 0/5 | 5.9562499493 | [1,1] |
| Second donors | 48 | 0/10 | 0/5 | 5.9562499493 | [1,2] |

Every family scores zero for every candidate. All substantive tie-breaks therefore tie; list order selects **first donors, layer 32**. The gate needs `ceil(0.75 × 10) = 8`; it fails. Validation correctly does not run.

These values match `selection.json`. Both adjudications agree on validity, decision checks and disposition; their only substantive record-format difference is the expected off-pod recording of the on-pod exit status. The compound pair criterion has no meaningful chance rate.

**Screen and allocation**

I independently reconstructed E1–E5, variant selection and calibration from the screen ledger: **48 families, 144 variants, 13 eligible variants**, with no eligibility or calibration discrepancy.

Attempt 3 repeats attempt 2 in **192/192 rows after removing timestamps**: numerical difference zero, hence no sense changes. The resulting allocation exactly matches the roles lock:

| Role | Families and variants |
|---|---|
| Exploration | cape A, dummy B, sage A, sling A, tank B |
| Validation | kiwi A, gag B, quarry A, cobbler B, crown B, conductor A |

**Quantitative claims**

Except for the description of the four late-sense misses discussed below, the reported quantities reproduce at the stated precision.

| Measure | Independent reconstruction |
|---|---|
| Early-opposite behaviour | **20/20 cells** |
| Early separation | Median **18.937500 nats**, range **12.187500–22.187500** |
| Convergence on both questions | **0/20 cells** |
| Larger late question gap | Median **8.187500 nats**, range **3.937500–16.937500** |
| All five arms classify the clue’s sense | **16/20 cells** |
| Opposed, clean, agreeing final margins | Medians **5.281250, 10.343750, 11.687500 nats**, respectively; **40 question margins per category** |
| Opposed below clean | **40/40** |
| Agreeing above clean | **35/40** |
| Separation–gap association | Spearman **0.359248**; Pearson **0.366510**, over 20 cells |
| Within-family Spearman | cape **0**; dummy **0**; sage **0.447214**; sling **0.894427**; tank **0.447214** |
| Separation terciles | **0/6, 0/7, 0/7** converged; ranges **12.1875–16.71875**, **16.96875–20.3125**, **20.3125–22.1875 nats** |

These terciles divide ranked observations, not equal-width portions of the numerical range. A tied separation straddles the second cut.

Over **60 candidate pairs**, failure totals are exactly:

| Condition | Failures |
|---|---:|
| `late_gap` | 60/60 |
| `norm_resolves_early` | 48/60 |
| `late_sense` | 12/60 |
| `early_probe` | 8/60 |
| `early_behaviour` | 0/60 |

All other failure-condition totals are zero. Removing only the gap condition gives a best score of **2/10**, both sage pairs. Removing the null condition, early probe, or both gives **0/10**.

The boundary table also reconstructs. Values below are nats, rounded to two decimals; positive favours sense 0. I checked the natural column against attempt 2’s actual clean-arm ledger.

| Family | Natural clean | Masked clean | Masked null |
|---|---|---|---|
| cape | 0.88, −6.94 | −4.25, −7.75 | −7.88, −9.94 |
| dummy | 1.31, −0.50 | −3.06, −3.25 | 6.56, 3.13 |
| sage | 1.00, −9.38 | −6.75, −10.94 | 11.00, −0.12 |
| sling | 6.25, approximately 0 | 6.94, 1.69 | 10.62, 2.44 |
| tank | −0.31, 5.25 | 0.87, 4.81 | 4.19, 6.25 |

All five masked-clean boundaries classify a sense with adequate label mass: sense 1 for cape, dummy and sage; sense 0 for sling and tank. The null preserves the classified sense in cape, sling and tank, flips dummy, and leaves sage unresolved. Mean absolute null shift is **5.956250 nats**. The README’s one-decimal table conveys these values adequately.

Late probe–behaviour disagreements reproduce as **20/96, 19/96 and 12/96**, at layers 32, 40 and 48 respectively.

Attempt 2’s quoted comparisons also reconstruct:

- Separation medians: **11.562500 nats over 120 cells**, **14.484375 over 72 early-opposite cells**.
- Early-opposite convergence: **15/72**, median gap **4.000000 nats**.
- Opposed, clean and agreeing final-margin medians: **9.437500, 11.000000 and 12.281250 nats**, each over **240 question margins**.
- Late disagreements: **102/598, 69/598 and 62/598**.

The pre-specified recurrence rule is met: **20 early-opposite cells from five families**, with **20/20 exceeding 2 nats**, versus requirements of at least four cells, two families and more than half exceeding the bound.

These are dependent exploratory counts. Neither the correlations nor the zero convergence count supplies a population-level uncertainty estimate.

**Findings, ranked by severity**

1. **Moderate — The four misses are correctly identified, but their common explanation is inaccurate.**  
   [Result README, line 20](D:/introspective-correlates/docs/results/sprint-phase2-v3/README.md:20).

   The claim that every miss “still followed its early sense on one” question is false for sling, first donors, clue 1. Its two margins both favour the clue; one is simply below the required strength threshold.

   | Miss | Margins oriented toward the clue, nats | Actual failure |
   |---|---|---|
   | dummy, second donors, clue 0 | 7.625, −4.188 | One confidently wrong question |
   | sling, first donors, clue 0 | 8.188, −0.187 | One weak, wrong-sign question |
   | sling, first donors, clue 1 | 0.125, 5.625 | Both favour clue; one below 0.35 |
   | tank, second donors, clue 1 | 4.000, −2.687 | One confidently wrong question |

   Replace the common explanation with “two confidently wrong questions, one weak wrong-sign question, and one weak correct-sign question.” The **16/20** total and gate remain unchanged.

2. **Moderate — “The instrument worked” needs the qualification “the specified parity check passed.”**  
   [Result README, lines 12–14](D:/introspective-correlates/docs/results/sprint-phase2-v3/README.md:12), [plan, line 7](D:/introspective-correlates/docs/plan.md:7).

   Exact equality of recorded behavioural and probe summaries is strong implementation evidence alongside the source inspection. It does not independently establish equality of every hidden state, every logit, or every attention weight. Sham also exercises a different visibility setting from the push arms.

   More importantly, parity success does not qualify the intended semantic instrument: layout transfer fails, the null resolves four families, and early-probe qualification fails in 8/60 candidate pairs. The record already distinguishes history qualification later; make that distinction equally clear in the opening finding.

3. **Moderate — Recurrence is established operationally, but the layout prevents the stronger comparison the redesign was meant to inform.**  
   [Result README, lines 24 and 73](D:/introspective-correlates/docs/results/sprint-phase2-v3/README.md:24), [plan, line 7](D:/introspective-correlates/docs/plan.md:7).

   The fixed recurrence rule is satisfied without ambiguity. It licenses saying that opposite behavioural readings and final equivalence failed to coexist **for these masked layouts and donor choices**.

   It does not isolate artificial versus natural induction as the cause of the earlier trade-off: layout changed the clean baseline in **5/5 families**, and the masked histories had substantially stronger early separation. The tested histories reverse or confirm an already resolved baseline. The README’s main layout qualification is appropriate; carry it into the recurrence sentence in the plan.

   **This does not change the frozen disposition.** Revision 2 explicitly makes sham inexactness the only `masked_instrument_failed` condition. Layout resolution was prospectively disclosed, and no parity fault occurred. Scientifically, history qualification failed; procedurally, this is the last redesign’s gate failure, not an untested redesign eligible for a fault retry. Closure follows directly from [the frozen stopping condition, line 146](D:/introspective-correlates/docs/sprint-phase2-v3.md:146).

4. **Moderate — The explanation of null failures attributes too much to layout.**  
   [Result README, line 55](D:/introspective-correlates/docs/results/sprint-phase2-v3/README.md:55).

   The statement that failures “mostly reflect the layout” is not causally identified. The clean baseline is already resolved, but adding the null moves margins by **5.96 nats on average**, reverses dummy and makes sage unresolved. Layout and null content both matter observationally; their causal contributions are not separated.

   State instead that the null criterion was applied to an already resolved baseline and therefore cannot receive its original interpretation as testing whether an irrelevant context resolves an unresolved boundary.

5. **Low — Restore two alternative explanations explicitly in this result record.**  
   [Result README, lines 74–78](D:/introspective-correlates/docs/results/sprint-phase2-v3/README.md:74).

   The existing layout, donor retrieval, readout and scale caveats are sound. Add:

   - **Calibration transfer:** probe anchors and donor calibration come from the natural screen layout, not the masked layout. Their calibrated thresholds need not retain the same meaning after that change.
   - **Context-content specificity:** one setting-bearing null and unmatched donor content/token counts do not distinguish retained interpretation from broader contextual priming. The addendum discloses this limitation; the result should retain it.

   Also avoid implying that the observed early separation is a demonstrated minimum necessary for induction. Only two donor configurations were tested.

I found **no high-severity defect requiring withdrawal or rescoring**.

**Validity, provenance and remaining limits**

- **Checksums:** all **15/15** entries in the retained `SHA256SUMS` match the retained files byte for byte, including both raw ledgers. Every repository `attempt3/` file matches its retained counterpart; both repository derived files match their external copies.
- **Frozen sources:** the relevant implementation and three addendum files have no differences between the run commit and reviewed snapshot. Material LF SHA-256 reconstructs as **`4ef258ae4b368ca1de237162b1392659639df2ef43f57aae3d12e5cc8c7acfe4`**.
- **Execution:** all five step records exit zero. Recorded session timing is **23:05:27–23:18:48 UTC**: verification **40 seconds**, screen **584 seconds**, exploration **177 seconds**. The family log gives **35–36 seconds** each. These support the README’s rounded durations.
- **Environment:** session, setup, GPU and package records agree on the pinned checkpoint revision, A100 80GB PCIe, BF16, Python 3.12.10, torch 2.6.0+cu124 and transformers 4.57.6. Source inspection found the intended additive-mask path and no direct donor-to-tail permission.
- **Cost:** the reported pod interval is **1,141 seconds = 0.316944 hours**. At the supplied **$2.09/hour**, that is **$0.662414**, consistent with **0.32 hours/about $0.66**. Adding it to the previously rounded $7.91 gives **about $8.57/$40**. Provider billing and pod creation/termination events are owner/orchestrator records, not independently authenticated invoices here.
- **Exposure:** cape, sage and tank are open development families; dummy and sling became open through attempt 2 and remain so. There is no remaining Phase 2 reserve. The six locked validation families remain **fresh for history evaluation**, after three clean screens; they are not unseen or automatically qualified for another layout. The other 24 pool families are screen-only and ineligible under this screen. Registry retirements remain mint, boxer and page to development; this attempt provides no evidence of new confirmation exposure.

The pinned Python interpreter failed to start because its referenced Windows Python executable was unavailable. Consequently, I did **not** rerun the Python adjudicator, software-control suites or model inference. JavaScript independently reconstructed the scientific decisions and reported statistics; source inspection and retained records support the execution assessment. I did not independently rehash the former pod’s weight shards, inspect live GPU attention tensors, or authenticate provider charges. Those limits do not affect the reconstructed gate decision.
````

## Investigator's answers (4 December 2026)

The review confirms the frozen disposition (`exploration_gate_failed`) and the route's closure, with no discrepancy in any decision or figure. All five findings concern wording or interpretation, and all are adopted in the result record and the plan.

1. **Moderate: the four late-sense misses. Accepted.** They are now listed with their margins: two have one question confidently against the clue, one has a question weakly against it, and one has both questions towards the clue with one below the threshold. The 16/20 total is unchanged.
2. **Moderate: "the instrument worked". Accepted.** The opening finding now says that the specified parity check passed but the history instrument did not qualify. Parity compares recorded summaries, not every hidden state, and the sham uses a different visibility setting from the push arms. The layout, the null and the early probe all failed to qualify the semantic instrument. The plan says the same.
3. **Moderate: what recurrence licenses. Accepted.** The record and the plan now say only that, for these masked layouts and donor choices, opposite early readings and convergence did not coexist. This does not isolate artificial against natural induction, because the layout resolved the clean baseline and the separations were stronger. The review's procedural conclusion is recorded: the layout was disclosed in advance and no parity fault occurred, so this is the last redesign's gate failure under the frozen stopping conditions, not an untested redesign.
4. **Moderate: the null failures attributed to the layout. Accepted.** The record now says the null criterion was applied to an already resolved baseline, so it cannot carry its intended meaning. Layout and null content both moved the readings, and this run does not separate them.
5. **Low: two alternative explanations. Accepted.** Calibration transfer (the probe's prototypes and calibration come from the natural layout) and context-content specificity (one setting-bearing null, unmatched donors) are added. The record also no longer implies that the observed separations are a minimum any induction needs, and it notes that the counts are dependent and carry no population-level uncertainty.

