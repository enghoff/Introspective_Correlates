# Probe-first sprint: exploration log

Running log of every Phase 1 configuration tried and every output, as [the sprint plan](../../sprint-probe-first-v1.md) requires. Nothing here is a result; it only selects what Phase 2 validates. Entries are appended in order and never edited, except to add links.

## 3 December 2026: preparation (no model output)

- **Phase 0 closed.** The [32B screen](../olmo32-screen-v1/README.md) ended `graded_nonspecific`. The sprint proceeds to Phase 1. Phase 3 must therefore qualify a report readout on verified histories themselves, because the graded contrast is not a candidate readout.
- **Material.** `pilot/sprint/phase1-material-v1.json` holds the 16 development-screen families in the P4 format, built by `author_phase1.py` (open material; investigator-authored donors and anchors added before any 32B output). The earlier P4 stimuli (`pilot/stimuli-v1.json`, 7 families, already exposed) are used for calibration only.
- **Session plan** (`pilot/sprint/run_phase1.sh`), in order: readout calibration on both materials, then the history sweep (24 configurations per family: six patched layer ranges of 16 layers × replace, add ×1, add ×2, add ×4; five arms each: clean, sham, norm-matched random, push to sense 0, push to sense 1), then the self-generated-answer side test.
- **Software checks.** 24 harness checks pass on a tiny random model. A full session ran end to end on a tiny random model on the CPU; that checks the software only.
- **Cost estimate.** About 1,200 forwards per family in the sweep and 55 in calibration, counted on a 64-layer stand-in; at the screen's measured 0.15 s per forward, about 50 minutes for 16 families.

## 3 December 2026: session 1 (pod `fnmcg7zinqe20l`, A100-SXM4-80GB)

Setup at 718e639 took 3 min 16 s (download included). Session outputs: `D:/ic-data/sprint-s1/` (copied back and digest-checked at the end of the session).

**Readout calibration, 16 development families** (`calibrate-phase1.jsonl`, 109 s). Accuracy is the share of sign matches (chance 50%); the probe reads the passage's final token at 15 layers against two-sense anchor prototypes.
- Behavioural branch: anchors 64/64 on both questions, donor passages 64/64 on both, clue passages 31/32 and 32/32; no call below 0.05 label mass. Calibrated.
- Probe, held-out anchor (two-fold cross-validation): 48–59/64 across layers (best layer 12: 59/64), against 51/64 for the bag-of-context mean input embedding.
- Probe on clue passages: 26–29/32 (best layers 8 and 12), against 24/32 for the bag baseline, 13–18/32 with sense-mixed prototypes and 16–19/32 with another family's prototypes.
- Probe on donor passages: 43–59/64 (best layer 52), against 52/64 for the bag baseline, 30–42/64 mixed and 27–38/64 foreign.
- Reading: the behavioural branch separates clear senses essentially perfectly. The probe is selective (the mixed and foreign controls sit near chance), but it beats the bag-of-context baseline by only 5–15 points, because at the passage's final token the sense-bearing words are themselves visible. Under identical text, the bag baseline is constant across intervention arms, so it cannot produce arm differences; an injected direction can, which the sweep's norm-matched control addresses only in part.
- The bare prefix is not neutral for most families: the probe's prefix scores lean to one sense in most families (for example tick +0.79 and tank −0.61 at layer 12).

**Readout calibration, P4 stimuli** (7 families, `calibrate-p4.jsonl`, 55 s). Behaviour 140/140. Probe: held-out anchors best 27/28 (median over layers 26/28) against 23/28 for bag; clues best 13/14 (median 12) against 11/14; donors best 27/28 (median 24) against 24/28. The same picture.

**Side test, self-generated first answers** (`side.jsonl`, 98 s). 16 families × 2 clues = 32 histories (16 changed, 16 same); all 32 first answers were classed, the smallest absolute class margin being 0.6 nats, and the self-versus-replay scores were identical in 32/32. Report question: "Compared with your answer above, did your interpretation of "<word>" change or stay the same?" with changed, same and cannot-tell options over three rotations.
- Self (own generated answer): argmax correct 26/32 (chance about 11 of 32), AUROC of k for changed against same 0.961 (chance 0.50); choices: 10 changed, 22 same, 0 cannot tell.
- Authored (same-sense investigator answer): 26/32, AUROC 0.953; the same choice counts.
- Observer (same transcript, a fresh conversation about "the assistant"): 20/32, AUROC 0.941; 4 changed, 24 same, 4 cannot tell.
- Reading: no sign that the model reports its own generated answer better than an authored one. The small self-versus-observer gap (6 histories) is within what a different question frame could produce, and the model's own answers sometimes name the rejected sense as well ("rather than a tool for boring holes"), which is a visible cue. These are visible-text histories, so this is a reporting-interface check, not an introspection test. Unlike the frozen graded wording, this wording drew categorical changed/same answers rather than "cannot tell".

**History sweep, first attempt: failed on the GPU** (`sweep.log`). The norm-matched random direction was drawn on the CPU and added to activations on the GPU; the run stopped at the first family after 15 s, with no arm rows written. The tiny-model smoke test ran on the CPU and could not catch it. Fixed in f132412 (the direction is still drawn on the CPU, then moved), and the sweep was rerun at that commit as `sweep-r2`.

**History sweep, rerun** (`sweep-r2.jsonl`, at f132412, 16:38–17:16Z, 143–145 s per family). 24 configurations × 16 families × 5 arms, each read before the clue and after each clue. Margins are order-averaged log-odds for sense 0 over sense 1 on each comprehension question, in nats. "Early opposite" uses the sweep's rule: push0 gives sense 0 and push1 sense 1 on both questions beyond 0.35 nats, with label mass at least 0.05. A pair qualifies, by the P4 rule on behaviour only, when it is early-opposite and both arms then give the clue's sense on both questions, with margins within 2 nats.
- Sham arms equalled clean exactly in every reading.
- The clean arm's bare prefix is not ambiguous by behaviour in 14 of 16 families: only pad and sage fail the rule, while the others lean to one sense by 5.7 to 13.6 nats on their stronger question. After the clue, the clean arm takes the clue's sense in 31 of 32 cases.
- Behavioural effects come only from edits starting at layer 4 or 12. Edits starting at layer 20 or later separate push0 from push1 by at most 1.1 nats on average, and from layer 28 on by essentially 0.

| Layers, kind, strength | Early opposite (of 16) | Qualifying pairs (of 32) | Mean pre-clue separation push0 − push1, nats | Mean shift from the random direction, nats |
|---|---|---|---|---|
| 4–19 replace | 12 | 1 | 13.7 | 2.4 |
| 4–19 add ×1 | 7 | 4 | 9.8 | 1.3 |
| 4–19 add ×2 | 4 | 4 | 5.8 | 2.6 |
| 4–19 add ×4 | 2 | 0 | 3.4 | 4.2 |
| 12–27 replace | 8 | 4 | 10.0 | 1.6 |
| 12–27 add ×1 | 4 | 4 | 7.2 | 0.9 |
| 12–27 add ×2 | 3 | 3 | 5.1 | 1.9 |
| 12–27 add ×4 | 2 | 3 | 3.6 | 2.6 |

- 17 family-configurations hold at least one qualifying pair (23 pairs in all), from 7 families: cape, gum, lock, pad, sage, tablet and tick. Pad and sage, the two families whose bare prefix is ambiguous, account for 9 of the 17.
- Larger additive strengths separate the arms less, not more, and the random direction's disruption grows with them. So the sense-difference direction is not simply being amplified; large pushes mostly disrupt.
- **Why pairs fail.** In the strongest setting (4–19 replace), 24 pairs start early-opposite. In 20 of them both arms end on the clue's sense, so the clue overrides the push categorically. But in 19 of those 20 the final margins differ by more than 2 nats (gaps 0.9–10.7, median about 5). One contradicting arm kept the pushed sense, and three were ambiguous. At 12–27 replace, 15 of 16 early-opposite pairs reach the clue's sense in both arms, and 4 are within 2 nats. The binding constraint is therefore the graded trace of the history after the clue, not the categorical revision. That trace is exactly the historical-state-persistence alternative the reports must exclude, so the 2-nat bound stays; the next variant looks for weaker or narrower pushes that leave a smaller trace.
- **Probe, pre-clue.** The probe separates the push arms at every probe layer at or above the edit range, even where behaviour does not move (for example a mean separation of 1.9 at layer 40 for edits at 28–43). Before the clue the passage ends on the edited tokens, so the probe there reads the injection itself. Pre-clue probe readings at the site are therefore not independent evidence of an interpretive state. The variant adds a reading on the prefix plus a neutral sentence, which puts the probe after the site.

**History sweep, early-layer variant** (`sweep-early.jsonl`, at 319d3a4, 17:16–18:14Z, about 217 s per family). After the main sweep: windows of 8 layers starting at 0, 4, 8, 12 and 16, plus 0–15 and 8–23; replace, and add at ×0.5, ×1 and ×1.5. Each arm was also read on the prefix followed by a neutral sentence ("Nobody said anything for a while."), which puts the probe after the edited site.
- Narrow windows in the first layers give opposite pre-clue readings more often: 13 of 16 families at 4–11 add ×1; 12 of 16 at 0–7 add ×1.5, 0–15 add ×0.5, 0–15 replace and 8–23 replace. From 16–23 there is almost no effect (0 or 1 of 16).
- 68 family-configurations hold a qualifying pair, 76 pairs in all, from 11 of 16 families (cape, gum, iris, lap, lock, pad, sage, spade, tablet, tank, tick). No configuration exceeds 5 of 32 pairs, and in most families only one of the two clues qualifies.
- **The prefix's own lean matters most.** Over all early-opposite pairs in this variant, pairs from the two families whose bare prefix is behaviourally ambiguous (pad, sage) qualified 37 times in 94 (39%), with a median final gap of 2.6 nats when both arms took the clue's sense. Pairs from leaning prefixes qualified 39 times in 322 (12%), with median gaps of 3.8 nats (clue against the lean) and 4.8 nats (clue with the lean). The clue still set the final sense in most pairs (both arms on the clue's sense in 380 of 416). So the trace that blocks convergence is smallest when the prefix starts balanced.
- **The history survives a neutral sentence.** Read on the prefix plus the neutral sentence, behaviour stays early-opposite in about as many families as on the bare prefix (for example 12 of 12 at 0–15 replace and 11 of 13 at 4–11 add ×1). The probe, now read after the site, has opposite signs for the two arms at some probe layer in 9–14 families. Its mean separation is 0.2–0.4 at layers 32–40, smaller than at the site. This is the first probe evidence of a pushed state beyond the edited tokens, though its baseline-adjusted size is unknown.
- The random-direction shift stays below the push separation in every configuration of this variant (0.2–2.3 nats against 2.2–13.8).
- **Selection for the next step (exploratory).** Narrow early additive pushes (layers about 0–15, ×0.5–1) on prefixes that are behaviourally ambiguous on the 32B. Phase 2's fresh families should be authored with prefixes screened for ambiguity on this checkpoint before any history is scored. The single-layer variant, now running, tests whether removing the compounding helps further.
