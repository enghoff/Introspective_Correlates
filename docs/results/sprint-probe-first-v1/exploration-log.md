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
