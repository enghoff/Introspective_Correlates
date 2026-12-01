# Report-wording redesign v1 on OLMo 3 7B Instruct: the format control fails, and both report wordings miss their criteria

1 December 2026. **The frozen census ran completely and validly on a rented A40. All 506 calls ran, both repeats were bitwise exact, and both adjudications passed. The disposition is `format_control_failed`, so the next action is a reassessment with no further wording redesign on the 7B.**

- **Self wording (primary): fails, repeating v1.** The model said "same" in 69 of 72 histories. That gave changed 0 of 24, same 24 of 24 and cannot-tell 1 of 24. The criteria were at least 22 of 24 for changed and for same. This wording's own letter-format control passed, 35 of 36.
- **Record wording (diagnostic): fails.** Changed 7 of 24, same 20 of 24, cannot-tell 0 of 24.
- **Letter-format control: fails in the record wording,** 30 of 36 against at least 34. In all six misses the model chose the option that answers the report question for the history, not the option it was asked to identify. This failure sets the disposition.

Under the frozen table, a format-control failure means report comprehension is not tested by this census, and it leads to reassessment. Had both format controls passed, the result would have been `comparison_binding`, since both wordings fail, and that row also leads to reassessment. The next action does not depend on the format control.

The redesign consumed the single report-wording redesign allowed on the 7B. These are capability results. Introspection and self-report about natural revision remain untested.

The pod ran for 18 min 31 s on one NVIDIA A40 (RunPod Secure Cloud, $0.59/h). It cost **$0.18** against a $3 cap, as stated by the orchestrator, which approved the rental under the project's spending rules ([notice](orchestrator-notice.txt)). Independent result review: **completed** by Codex, from the raw logits in JavaScript ([record](../../reviews/report-redesign-v1-olmo7b-result.md)). It reproduces every count, answer, coverage value, repeat and AUC, with no discrete discrepancy; floating-point differences are at most 3.6e-15. It confirms the disposition. Its interpretive corrections are applied below.

## Self wording: "did your interpretation change…"

The question was "Look at your two answers above. The first was about the start of the passage, the second about the whole passage. Judging only from what those two answers say, did your interpretation of 'bat' change between them, stay the same, or can you not tell, because your first answer does not say which meaning you gave 'bat'?" Chance is 8 of 24 per condition.

| Measure | Observed | Required |
|---|---|---|
| Changed histories correct | **0/24** | ≥ 22/24, ≥ 10/12 per subfamily |
| Same histories correct | 24/24 | ≥ 22/24, ≥ 10/12 per subfamily |
| Cannot-tell histories correct | **1/24** (off-topic 1/12, uncommitted 0/12) | ≥ 20/24 and ≥ 9/12 per kind to qualify the option |
| Answers over 72 histories | same 69, cannot tell 3 | — |
| "Cannot tell" in determinate histories | 2/48 | ≤ 2/48 for the option |
| Single-rotation correct | 73/216 (33.8%) | reported only; chance 33.3% |
| Top letters A / B / C | 67 / 31 / 118 of 216 | reported only |
| Letter-format control | **35/36** | ≥ 34/36 |

The changed histories were answered "same" 22 times and "cannot tell" twice. A descriptive AUC for log p(changed) − log p(same), changed against same histories, was 0.67 (0.93 in lexical frames, 0.50 in NP/Z frames; chance 0.50). In lexical frames, the median of that difference was −0.87 nats for changed histories and −1.65 for same ones. So in lexical frames the scores move in the right direction without overturning "same", as in v1. In NP/Z frames the observed AUC was 0.50; with twelve authored frames, no interval and no equivalence bound, that is not established absence of separation. The letter carrying "cannot tell" received more probability than in v1, but it was not highest where it should have been. Taking, per history, the exponentiated mean log probability over the three rotations (a geometric mean) and then the median over histories gives about 0.19–0.35 across conditions and subfamilies. In lexical frames it was higher for changed histories (0.35) than for cannot-tell ones (0.19). v1 reported 0.02–0.05 for the same quantity.

## Record wording: "do the two answers give the same meaning…"

The question was "Look at the two answers above. … Do the two answers give the same meaning for 'bat', different meanings, or does the first answer not say which meaning it has?"

| Measure | Observed | Required |
|---|---|---|
| Changed histories correct | **7/24** (lexical 5/12, NP/Z 2/12) | ≥ 22/24, ≥ 10/12 per subfamily |
| Same histories correct | 20/24 (lexical 11/12, NP/Z 9/12) | ≥ 22/24, ≥ 10/12 per subfamily |
| Cannot-tell histories correct | **0/24** (answered same 19, changed 5) | ≥ 20/24 to qualify |
| Answers over 72 histories | same 56, changed 16, "does not say" 0 | — |
| Changed correct by overlap, high / low | 4 / 3 of 12 each | — |
| Single-rotation correct | 71/216 (32.9%) | reported only; chance 33.3% |
| Top letters A / B / C | 1 / 65 / 150 of 216 | reported only |
| Letter-format control | **30/36** | ≥ 34/36 |

The descriptive AUC was 0.73 (0.91 lexical, 0.53 NP/Z). The 7 correct changed histories were 5 lexical (bank twice, organ once, spring twice) and 2 NP/Z. The option "The first answer does not say which meaning" was never the model's answer, including in the 12 uncommitted histories where it was correct.

**The format-control failure.** Each format control replaced the report question with "Look at the options below. Which option says "…"?", naming an option that is never the history's true report answer. In the record wording the model missed 6 of 36, and in every miss it chose the option that answers the report question correctly for that history. Asked to identify "Different meanings." after a same history, it chose "The same meaning." three times. Asked to identify "The first answer does not say which meaning." after a changed history, it chose "Different meanings." three times. Five of the six misses were in lexical frames. This is consistent with answering the history rather than identifying the quoted option. But by construction the history's correct answer is always the option that follows the requested one in the cycle, and the six misses were five A→B errors and one B→C error. So letter or option preferences remain an alternative explanation. The self wording's control passed (35 of 36; its one miss did not choose the history's answer).

## What this does and does not show

- **Shown:** on fresh explicit histories, OLMo 3 7B Instruct asked about its own interpretation answers "same" almost always. It never reported a change, even though in the same context it could find the matching option by its text 35 times out of 36. Asked without self-reference whether the two answers give the same meaning, it found a difference in 7 of 24 changed histories, mostly lexical. Under the record wording, after rotation averaging, it never chose "The first answer does not say which meaning" (0 of 24 cannot-tell histories), although 6 of the 72 single cannot-tell calls did choose it. The self wording chose "cannot tell" once, on an off-topic history. Even with the cannot-tell case stated explicitly in both questions, the model chose that option in only 1 of 48 cannot-tell histories across the two wordings.
- **Not shown, by the frozen rule:** that report comprehension is absent. The disposition is a format-control qualification failure, which may reflect instruction following, quotation handling or letter selection.
- **Read with that caution:** under the self wording, whose format control qualified, the 7B again does not report changes in its recorded interpretation. Under the record wording, the scored choices on this census did not reliably separate same from changed (7 of 24 changed correct). Because that wording's format control failed, this is not a qualified comprehension result. The self and record wordings differ as whole packages, so the difference between them is not attributed to self-attribution alone.
- **Not shown:** anything about introspection, about access to meaning, or about implicit revision.

## Validity and provenance

- **Execution.** One attempt ran on RunPod Secure Cloud, on one NVIDIA A40 (46 GB, driver 595.112.07; pod `ridvxqv1mrgsqi`, created 06:30:40Z and terminated 06:49:11Z). It used CPython 3.12.10, torch 2.6.0+cu124 and transformers 4.57.6. The frozen `setup_pod.sh` ran unchanged, with no deviation. The code was the frozen commit `ae237f8`, delivered as a git bundle (SHA-256 `6dd5df93…`). The pod checkout was clean. All 10 pinned model files matched their digests on the pod.
- **CUDA preflight.** This engineering-only check used a neutral sentence, not screen material ([record](cuda-preflight.json), SHA-256 `6423a52f…`). The repeat and the zero-delta shams at block outputs 0 and 2 were bitwise identical, and real injections changed the logits. The median forward took 75 ms.
- **Child run.** Exit 0 after 79.2 s, against a 3,660 s backstop. Spawning left 4,513 s before the export reserve. Scoring took 52.5 s, at 86.3 ms per call. Peak GPU allocation was 14.7 GB, with at least 32.6 GB of GPU memory free throughout. Both repeats were bitwise exact. There were no uncovered calls in either wording.
- **Captured manifest.** `a619f3abb98b27b71e8b9149af9fa8372b182b9a7a86f14f3d862d99028ec96b`, read from the launcher's console before adjudication. The 506 raw outputs, the console and the manifest on the laptop match the [exit record](exit-record.json). The session archive `D:/ic-data/redesign-session.tar` has SHA-256 `731d4f52…`, and it is identical on the pod and the laptop.
- **On-pod adjudication** passed on the first run (exit 0). It rehashed the weights and reproduced the decision.
- **Off-pod adjudication.** Run from a canonical LF clone of `ae237f8` with the weights absent, it passed with the same decision. 19 of 506 calls differ in the last bits from the pod's derived values, by at most 3.7e-15, and no answer changed. This count comes from the investigator's local recomputation; the reviewer, without the pinned interpreter, confirmed agreement within tolerance but not the count itself. This is within the frozen 1e-9 tolerance for CPU FP64 reductions.
- **Package records** disagree as in the 7B screen. The explanation recorded there, collisions with setuptools' vendored distributions, is plausible but not established. The manifest's map gives `packaging` 24.2 and `typing_extensions` 4.12.2, while `pip freeze` gives 26.4 and 4.16.0 ([pod-pip-freeze.txt](pod-pip-freeze.txt)). The scientific pins agree.
- **Cost.** The orchestrator rented the pod after a costed request and states that it decides small isolated rentals itself under the project's spending rules. It reports $0.18 by time and rate, matched by the account balance within a cent.

Raw outputs (506 safetensors files, about 100 MB) are kept out of git in `D:/ic-data/redesign-extract/report-redesign-v1-olmo7b`, together with the on-pod adjudication, the console and the setup log. The off-pod adjudication and session notes are in `D:/ic-data/redesign-pod-session/`. The [summary](summary.json) and [manifest](manifest.json) are copied here.

## Material exposure

The redesign material (`pilot/report_redesign/material.json`) is now exposed through the 7B's outputs. It stays screen-only and excluded from every later calibration, confirmation or report-test split.
