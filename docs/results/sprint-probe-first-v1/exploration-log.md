# Probe-first sprint: exploration log

Running log of every Phase 1 configuration tried and every output, as [the sprint plan](../../sprint-probe-first-v1.md) requires. Nothing here is a result; it only selects what Phase 2 validates. Entries are appended in order and never edited, except to add links.

## 3 December 2026: preparation (no model output)

- **Phase 0 closed.** The [32B screen](../olmo32-screen-v1/README.md) ended `graded_nonspecific`. The sprint proceeds to Phase 1. Phase 3 must therefore qualify a report readout on verified histories themselves, because the graded contrast is not a candidate readout.
- **Material.** `pilot/sprint/phase1-material-v1.json` holds the 16 development-screen families in the P4 format, built by `author_phase1.py` (open material; investigator-authored donors and anchors added before any 32B output). The earlier P4 stimuli (`pilot/stimuli-v1.json`, 7 families, already exposed) are used for calibration only.
- **Session plan** (`pilot/sprint/run_phase1.sh`), in order: readout calibration on both materials, then the history sweep (24 configurations per family: six patched layer ranges of 16 layers × replace, add ×1, add ×2, add ×4; five arms each: clean, sham, norm-matched random, push to sense 0, push to sense 1), then the self-generated-answer side test.
- **Software checks.** 24 harness checks pass on a tiny random model. A full session ran end to end on a tiny random model on the CPU; that checks the software only.
- **Cost estimate.** About 1,200 forwards per family in the sweep and 55 in calibration, counted on a 64-layer stand-in; at the screen's measured 0.15 s per forward, about 50 minutes for 16 families.
