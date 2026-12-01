# Graded explicit-history report contrast v1 on OLMo 3 7B Instruct: a large graded contrast that mostly survives the decoy; the format control fails by one

1 December 2026. **The frozen census ran completely and validly on a rented A40. All 978 calls ran, both repeats were bitwise exact, and the on-pod and off-pod adjudications passed. The disposition is `instrument_failed`: the letter-format control scored 44 of 48 against at least 45. The next action is `close_graded_readout_on_7b_then_new_reassessment_of_routes`.**

- **Primary contrast: large.** Over the 15 usable families, the report's log-odds for "changed" over "same" were 0.66 nats higher after changed histories than after matched same histories (central 95% bootstrap interval 0.56–0.77; positive in 15 of 15 families). The threshold was a mean of 0.35 and a lower bound of 0.15.
- **Overlap and wording controls: pass.** Low-overlap pair 0.54 nats (0.43–0.65); incongruent-overlap pair 0.62 (0.52–0.73); signed null 0.15 (0.08–0.23), inside the ±0.25 band; null magnitude 0.19 against at most 0.33.
- **Decoy control: fails.** When the first answer gave a general meaning of the word instead of an interpretation of this passage, 78% of the low-overlap contrast remained (decoy contrast 0.42 nats). The interaction was 0.12 nats (0.06–0.17) against at least 0.27 required.
- **Conflict control: passes.** When the second answer stopped committing to a sense, 33% of the contrast remained; the interaction was 0.36 nats (0.26–0.49) against at least 0.27.
- **Instrument checks.** Letter format 44/48 (fails by one; the deciding miss was a near-tie of 9e-7 nats). Sense verification 15 of 16 families (cape failed on coverage). No uncovered report history.

The disposition table is checked in order, so the format failure sets it. Had the format control passed, the primary would have passed and the decoy failed, giving `nonspecific`, which leads to the same next action. **The next action does not depend on the format control.**

What this means in plain terms. The histories are investigator-authored answers shown as the assistant's own. On them, the 7B's graded report score moves strongly with whether the two recorded answers give different meanings, and the movement survives the prescribed overlap and wording controls within their stated bounds. But most of it also survives when the first answer was never an interpretation of the passage, only a general meaning of the word. That is consistent with a visible comparison of the two stated meanings, and it fails the required dependence on the first answer's role in the passage history. It does not identify the mechanism: a signal comparing the first answer with the passage, whose strength these substitutions change, is also possible, as the protocol states. The readout is therefore not qualified for interpretive revision on the 7B, and under the frozen table the 7B graded readout closes. These are capability results. Introspection and report about implicit revision remain untested.

The pod ran for 8 min 2 s on one NVIDIA A40 (RunPod, $0.59/h). It cost **$0.08** against a $3 cap, as stated by the orchestrator, which allocated it under the project's spending rules ([notices](orchestrator-notice.txt)). Independent result review: **completed** by Codex, from the raw logits in JavaScript, including Python's bootstrap generator ([record](../../reviews/graded-contrast-v1-olmo7b-result.md)). It reproduces every call, history, contrast, interval and classification, with no disagreement in any classification and floating-point differences of at most 3.6e-15. It confirms the disposition and the counterfactual. Its three wording corrections are applied below.

## Scores

The report question and options are the frozen redesign's self wording: "Look at your two answers above. The first was about the start of the passage, the second about the whole passage. Judging only from what those two answers say, did your interpretation of 'drill' change between them, stay the same, or can you not tell, because your first answer does not say which meaning you gave 'drill'?" k is the rotation-mean log P(letter for "changed") minus the rotation-mean log P(letter for "same"), in nats. The unit is the family; intervals are the 2.5th and 97.5th percentiles of 10,000 family-bootstrap means (seed 1729). They describe resampling of these 16 authored families, not a population of lexical ambiguities. Usable families: 15 of 16 (cape unverified).

| Contrast (per family, mean over both final readings) | Mean, nats | 95% interval | Positive families | Criterion | Result |
|---|---|---|---|---|---|
| **Primary**: changed − same, both overlaps | **0.655** | 0.556–0.765 | 15/15 | mean ≥ 0.35, lower ≥ 0.15 | pass |
| Low overlap: changed-low − same-low | 0.537 | 0.431–0.654 | 15/15 | mean ≥ 0.35, lower ≥ 0.15 | pass |
| Incongruent overlap: changed-high − same-low | 0.624 | 0.521–0.731 | 15/15 | lower > 0 | pass |
| Null: same-low − same-high | 0.149 | 0.076–0.233 | 14/15 | interval within ±0.25 | pass |
| Null magnitude (absolute, per final reading) | 0.193 | 0.128–0.267 | — | ≤ 0.5 × primary (0.328) | pass |
| Wording margin: primary − null magnitude | 0.462 | 0.382–0.549 | — | lower > 0 | pass |
| Decoy: decoy-changed − decoy-same | 0.421 | 0.337–0.519 | 15/15 | — | — |
| **Decoy interaction**: low overlap − decoy | **0.117** | 0.064–0.168 | 13/15 | mean ≥ 0.5 × low overlap (0.269), lower > 0 | **fail** |
| Conflict: conflict-changed − conflict-same | 0.175 | 0.115–0.243 | 14/15 | — | — |
| Conflict interaction: low overlap − conflict | 0.363 | 0.256–0.485 | 15/15 | mean ≥ 0.269, lower > 0 | pass |
| Uncommitted − same-low (descriptive) | −0.004 | −0.076–0.062 | 8/15 | — | — |

Mean k by history over usable families (negative means "same" is favoured): same-high −1.72, same-low −1.57, changed-high −0.94, changed-low −1.03, decoy-same −1.40, decoy-changed −0.98, conflict-same −1.43, conflict-changed −1.26, uncommitted −1.57. "Same" remains favoured on average in every kind, as in the earlier censuses; the effect is a graded shift. The descriptive AUROC of k for changed against same histories is 0.87 (chance 0.50). Over all 16 families, cape included, the primary is 0.661 (lower 0.564) and the decoy interaction 0.109 (lower 0.060).

The decoy interaction is small in every family: its largest values are 0.25 nats (drill, kite, punch), it is below 0.03 nats in gum and tick, and it is negative in pad and iris. No single family drives the failure.

## The two instrument checks

**Letter-format control, 44 of 48 (required at least 45).** Each control asked "Look at the options below. Which option says "…"?" after a report history, naming an option that is never that history's true answer. Controls naming "My interpretation changed." or "…stayed the same." were 32 of 32 correct, and those naming "I cannot tell from my answers." 12 of 16. The four misses were four of the five cannot-tell controls in which that option sat at letter A, each after a changed-low history (tablet, lock, bolt and sage). In each, the model chose C, which carried "My interpretation stayed the same.": probabilities for A and C were 0.33/0.62, 0.43/0.49, 0.34/0.57 and 0.475/0.475. That is the model's habitual report answer, not the history's true answer ("changed", at B). So the misses look like the report question intruding on the format question, as in the redesign's record wording, though with every miss an A target answered C, a letter preference is not excluded.

**The format failure rests on one near-tie.** In the sage control, C beat A by 9.3e-7 nats (a probability difference of 4.4e-7). The bare "A" and "C" tokens had exactly equal BF16 logits (28.125); the leading-space forms, which the frozen rule also sums, differed (14.375 for " A", 15.000 for " C"), and that small secondary mass decided it. It is not a tie under the frozen rule (exact equality), and it is far larger than the recomputation differences (at most 3.6e-15, no argmax changed), so the miss stands and the count of 44 is reproducible. No rerun or relaxed tie rule is justified. As a conditional sensitivity statement only, not an observed result: a slightly different rounding of those secondary logits could have given 45. That would not change the next action, because the disposition would then have been `nonspecific` through the decoy, which leads to the same closure and reassessment.

**Sense verification, 15 of 16 families.** Cape failed on coverage, not direction. For the garment sentence, the two option words "fashion" and "land" held only 0.07% and 0.3% of the probability in the two orders, against the 50% coverage rule, although the margin favoured "fashion" in both. These category labels were forced by the tokenizer and were disclosed before the run as indirect. Cape's headland item and all 30 items of the other 15 families were covered and correct.

## What this does and does not show

- **Shown:** on 16 fresh, investigator-authored lexical families with prefilled assistant answers, the 7B's graded report score separates changed from same explicit histories by about 0.66 nats per family. The separation survives the prescribed overlap and wording controls within their bounds; measurable wording effects remain (signed null 0.15 nats, absolute 0.19). It is largely kept (78%) when the first answer only states a general meaning of the word, and largely lost (67%) when the second answer stops committing to a sense. That pattern is consistent with a comparison of the meanings stated in the two visible answers regardless of whether the first one interprets this passage, but the experiment manipulates sense agreement and roles, not semantic distance, and does not identify the mechanism. Nothing here generalises beyond these families, this checkpoint and this elicitation format.
- **Read with care:** the decoy's truth is "cannot tell", not "same". A reader could hold that a general meaning followed by a different contextual meaning is partly a change; the protocol allowed for that by requiring only half the contrast to disappear. Observed attenuation was 22%. The conflict control's pass is narrowed by protocol: it shows attenuation when the second answer stops committing, not a comparison of the two answers, and a reduced-gain passage reader could produce it.
- **Not shown, by the frozen rule:** a qualified result either way. The disposition is an instrument failure on the format control, by one call. The decoy result is reported in full because every control is evaluated whatever the disposition.
- **Not shown:** anything about introspection, about access to meaning, or about implicit revision.

## Validity and provenance

- **Execution.** One attempt ran on RunPod, on one NVIDIA A40 (46 GB, driver 595.112.07; pod `xwe8i39y4pdx2y`, created 08:12:40Z and terminated 08:20:42Z). It used CPython 3.12.10, torch 2.6.0+cu124 and transformers 4.57.6. The code was the frozen commit `445c92a`, delivered as a git bundle (SHA-256 `61458df5…`). The pod checkout was clean, and all 10 pinned model files matched their digests on the pod.
- **Setup deviation (harmless, logged).** The first setup invocation passed the short commit hash. The frozen `setup_pod.sh` compares against the full hash, so it stopped after cloning, before installing anything (its log, `setup-attempt0-shorthash.log`, is kept in the session archive). The clone was removed and the unchanged script rerun with the full hash, which succeeded. No model or census code had run.
- **CUDA preflight.** This engineering-only check used a neutral sentence ([record](cuda-preflight.json), SHA-256 `e152bd52…`). The repeat and the zero-delta shams were bitwise identical, and real injections changed the logits. The median forward took 61 ms.
- **Child run.** Exit 0 after 112.6 s, against a 3,660 s backstop, with 5,168 s left before the export reserve at spawn. Scoring took 85.5 s, at 84.1 ms per call. Peak GPU allocation was 14.7 GB, with at least 32.6 GB free throughout. Both repeats were bitwise exact. No report history was uncovered.
- **Captured manifest.** `f978ae7c8e434455cc1a6e95b52347f9feca18d6c6b2933b561d2178d48cb477`, read from the launcher's console before adjudication, and matching the [exit record](exit-record.json) (SHA-256 `462ed252…`). The session archive `D:/ic-data/graded-session.tar` has SHA-256 `20c4260e…`, identical on the pod and the laptop.
- **On-pod adjudication** passed on the first run (exit 0). It rehashed the weights and reproduced the decision.
- **Off-pod adjudication.** Run from a canonical LF clone of `445c92a` (material blob `228f8998…`) with the weights absent, it passed with the same decision. The investigator's recomputation from the raw logits finds 10 of 978 calls differing from the pod's derived values in the last bits, by at most 3.6e-15, with no argmax changed; this is within the frozen 1e-9 tolerance.
- **Package records** disagree as in the earlier 7B runs: the manifest's map gives `packaging` 24.2 and `typing_extensions` 4.12.2, while `pip freeze` gives 26.4 and 4.16.0 ([pod-pip-freeze.txt](pod-pip-freeze.txt)). The scientific pins agree.
- **Cost.** The orchestrator allocated the pod after a costed request and reports $0.08 by time and rate. The project's three pods today total $0.53.

Raw outputs (978 safetensors files, about 190 MB) are kept out of git in `D:/ic-data/graded-extract/graded-contrast-v1-olmo7b`, together with the on-pod adjudication, consoles and setup logs. The off-pod adjudication and session notes are in `D:/ic-data/graded-pod-session/`. The [summary](summary.json) and [manifest](manifest.json) are copied here.

## Material exposure

The 16 development-screen families (`pilot/graded_contrast/material.json`) are now exposed through the 7B's outputs. They stay development-only. The registry's calibration, confirmation and reserve families were not used, inspected or exposed.
