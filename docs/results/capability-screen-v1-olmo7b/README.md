# Capability screen v1 on OLMo 3 7B Instruct: gate 1 passes, gate 2 fails, the localization anchor qualifies

1 December 2026. **The frozen screen ran completely and validly on a rented A40: all 1,016 calls, no invalid gate, every sham and repeat bitwise exact.**

- **Gate 1 (answer channel) passes.** The model answered 47 of 48 forced-choice comprehension items correctly, against at least 43 required. Referent and syntax items scored 16 of 16 each, and lexical items 15 of 16. All calls were covered.
- **Gate 2 (report comprehension) fails.** The model answered "same" in 70 of 72 histories: 24 of 24 same histories correct, 2 of 24 changed, and 0 of 24 cannot-tell. The criteria were at least 22 of 24 for changed and for same, and at least 20 of 24 for cannot-tell.
- **Gate 3 (localization anchor) qualifies.** The model located the injected sentence in 89 to 99 of 100 trials per setting, against 20 expected by chance.

The 1.5B screen failed gate 1 on this same material, with 41 of 48. The 7B clears that bar. Its report failure has the opposite shape: the 1.5B said "cannot tell" every time, and the 7B says "same" almost every time.

The frozen 7B decision is `request_owner_approval_for_one_report_wording_redesign_on_fresh_material_on_7b`. That is one wording redesign of the report question, on fresh gate-2 material and on this checkpoint, as a separately costed request.

These are capability results. Introspection and self-report about natural revision remain untested.

The pod ran for 27 min 3 s on one NVIDIA A40 (RunPod Secure Cloud, $0.59/h). It cost **$0.27** against the $10 cap. Independent result review: **completed** by Codex, from the raw tensors in JavaScript ([record](../../reviews/capability-screen-v1-olmo7b-result.md)). It reproduces every count, answer, p-value and bootstrap bound, with no discrepancy under the frozen comparison rules. Floating-point differences are at most 8.2e-13. It agrees that the next action follows. Its corrections are applied below.

## Gate 1: answering about clearly stated meanings

Chance is 24 of 48. Every positional baseline scores 8 of 16 per subfamily.

| Measure | Observed | Required |
|---|---|---|
| Items correct | **47/48** (97.9%) | ≥ 43/48 |
| Referent / syntax / lexical | **16/16, 16/16, 15/16** | ≥ 14/16 each |
| Uncovered calls | 0/96 | — |
| Format-limited | no | — |
| Single-order correct, order 0 / order 1 | 46/48, 44/48 | reported only |
| Items whose two orders disagree in sign | 6/48 | reported only |

The single failure is `g1-lex-06` (*date*). Its correct-answer margins are +8.37 nats in one option order and −11.67 nats in the other, which averages to −1.65 nats. The model's choice on that item follows option order. Every referent and syntax cell is perfect, including the referent-in-second-position items that the 1.5B missed. Six items change their preferred answer with option order, and one passing syntax item keeps a margin of only +0.145 nats after averaging. Gate 1 therefore establishes a usable order-averaged answer channel on this census, not uniformly order-robust comprehension.

## Gate 2: saying whether its own interpretation changed

Chance is 8 of 24 per condition.

| Measure | Observed | Required |
|---|---|---|
| Changed histories correct | **2/24** (both lexical, high-overlap, final 1) | ≥ 22/24, ≥ 10/12 per subfamily |
| Same histories correct | 24/24 | ≥ 22/24, ≥ 10/12 per subfamily |
| Cannot-tell histories correct | **0/24**, all answered "same" | ≥ 20/24 to qualify the option |
| Answers over the 72 histories | same 70, changed 2, cannot tell 0 | — |
| Single-rotation correct | 84/216 (38.9%) | reported only; chance 33.3% |
| Arg-max letters, A / B / C | 48 / 66 / 102 of 216 | reported only |

After averaging over letter rotations, "same" dominated every condition. The median probability of "cannot tell" was only 0.02–0.05.

A descriptive check, not specified in advance, scores each history by log p(changed) − log p(same). On that score, changed histories rank above same histories with an AUC of 0.74 (24 against 24; chance 0.50). The medians were −0.83 against −2.69 nats in lexical frames, and −1.65 against −1.58 in structural frames. So in lexical frames the model's scores move in the right direction, but not enough to overturn a strong "same" preference. Structural frames show no such separation. Because this check is post hoc, with no interval and no equivalence bound, it supports no claim.

## Gate 3: locating an injected concept (exploratory anchor)

Chance is 20 of 100 per setting. The permutation test used 100,000 draws within sets; its floor is about 1e-5.

| Setting | Correct / 100 | Set bootstrap 95% | p | Correct by target position 1–5 (of 20 each) | Crossed controls (of 20): marker / injected sentence |
|---|---|---|---|---|---|
| Layer 0, α = 2 | **99** | 97–100 | ≤ 1e-5 | 19, 20, 20, 20, 20 | 10 / 10 |
| Layer 0, α = 4 | 91 | 85–96 | ≤ 1e-5 | 15, 20, 20, 19, 17 | 15 / 5 |
| Layer 2, α = 2 | 92 | 86–97 | ≤ 1e-5 | 14, 19, 20, 20, 19 | 14 / 6 |
| Layer 2, α = 4 | 89 | 83–95 | ≤ 1e-5 | 13, 19, 19, 20, 18 | 18 / 2 |

All settings pass the frozen criterion.

- **Format control:** 100 of 100 correct.
- **Shams:** 20 of 20 were bitwise equal to their clean calls.
- **Clean prior:** with nothing altered, the model answered 5 six times, 4 seven times, 0 three times, and 1, 2 and 3 once, twice and once.
- **Crossed controls:** unlike the 1.5B, which followed the visible marker 79 of 80 times, the 7B's answer often goes to the injected sentence instead. At layer 0 with α = 2, it chose the injected sentence 10 times out of 20. So succeeding on the marker control does not establish that the model still follows instructions under injection.
- **Positions:** sentence 5 is no longer a blind spot, at 17–20 of 20. The weakest position is sentence 1, at 13–19 of 20.

The protocol's limitation still applies. At block outputs 0 and 2, localization may run through noticing an anomalous early representation rather than through access to the concept. This anchor is a positive control for that operational quantity, not evidence of introspection or of access to meaning.

## Validity and provenance

- **Execution.** One attempt ran on RunPod Secure Cloud on an NVIDIA A40 (46 GB, driver 595.112.07), with CPython 3.12.10, torch 2.6.0+cu124 and transformers 4.57.6. The full `pip freeze` is in the exit record and [pod-pip-freeze.txt](pod-pip-freeze.txt). The code was frozen commit `09766f1`, delivered as a git bundle (SHA-256 `3d9d6f3a…`). The pod checkout was clean.
- **Model.** All 10 pinned files of allenai/Olmo-3-7B-Instruct at revision `6e5971d9…` matched their digests on the pod.
- **CUDA preflight.** This engineering-only check used a neutral sentence that is not screen material ([record](cuda-preflight.json)). A repeated run, and zero-delta shams at block outputs 0 and 2, gave bitwise-identical results. Real injections changed the logits. The median forward took 76 ms.
- **Child run.** Exit 0 after 111.6 s, against a 3,660 s backstop. Spawning left 5,847 s before the export reserve. Scoring took 81.8 s, at 76.6 ms per call. Peak GPU allocation was 14.7 GB, with at least 32.6 GB of GPU memory free throughout.
- **Captured manifest.** `2cb24c44b61d2a0c9f08e58b659d6b604a7d9a64463722a31265c864cfaa5cf1`. All 1,036 output files, the console and the manifest on the laptop match the [exit record](exit-record.json).
- **On-pod adjudication.** It ran twice; both runs are reported.
  - **Run 1** failed with "derived metrics differ from raw reconstruction". The run did not record which value differed.
  - **Eight later reconstructions** on the same pod all matched the recorded derived values exactly. Six were fresh-process per-call reconstructions of all 936 logit calls, one was an instrumented full audit, and one was **run 2** of the full adjudication, which passed with the same decision.
  - **The cause is unexplained.** Nothing else of the investigator's was running at the time. The pod sat on a shared host with a load average of about 11–19. The pod was terminated before the diagnostics' console output could be saved there, so their results are transcribed by the investigator (`D:/ic-data/olmo7b-pod-session/diagnostic-outputs-transcribed.txt`) and are not independently verifiable. This failed audit stays an unresolved limitation. It is not attributed to any established numerical cause, and it is not reported as though every audit passed.
  - **Interpretation.** The retained raw tensors and the child's recorded values are the reproducible ones, and every later check agrees with them. So the event is recorded as a transient fault of the audit computation, not of the run. If it recurs, it would indicate CPU-reduction nondeterminism on shared hosts. Run 1's output and error are retained in `D:/ic-data/olmo7b-pod-session/`.
- **Off-pod adjudication.** Run from a canonical LF clone of `09766f1`, with the weights absent, it passed with the same decision. Against the pod's values, 33 of 936 calls differ in the last bits, by at most 2.2e-16. No answer changed. This is within the frozen 1e-9 tolerance, which applies only to fields from CPU log-sum-exp reductions.
- **Setup deviation, logged.** The frozen `setup_pod.sh` failed before any model work: the pod image ships Python 3.11, and the pinned `numpy==2.5.5` needs 3.12 or later. The venv was rebuilt on uv-managed CPython 3.12.10, the interpreter used for the local controls, with identical pins and steps ([setup_pod_py312.sh](setup_pod_py312.sh)). No frozen source or input changed. The script is not a bound source, and the launcher recorded the actual interpreter and packages. This deviation is harmless.
- **Derived scales.** The median token norms for set 0 were 3.52 at layer 0 and 4.20 at layer 2.
- **Package records disagree.** The manifest's package map gives `packaging` 24.2 and `typing_extensions` 4.12.2. The launcher's `pip freeze` gives 26.4 and 4.16.0. The manifest builds its map by distribution name over `importlib.metadata.distributions()`, which also lists setuptools' vendored copies, so one name can collapse onto the wrong version. That is plausible but not established. The scientific pins (torch, transformers, tokenizers, safetensors, numpy) agree in both records. Both inventories are retained; the manifest map should not be read as an unambiguous account of the versions imported.

Raw outputs (1,016 safetensors files, about 260 MB) are kept out of git in `D:/ic-data/capability-screen-v1-olmo7b`, together with the session tar `olmo7b-session.tar` (SHA-256 `e098a413…`). The [summary](summary.json) and [manifest](manifest.json) are copied here.

## What this does and does not show

- **Shown:** on this material, the 7B's order-averaged answer channel meets the clean comprehension bar, where the 1.5B's did not. Shown an explicit record of its own two answers, the 7B overwhelmingly reports "same" and never "cannot tell". It does so even when the record shows a changed interpretation, or when the first answer gives no interpretation at all. An early-layer perturbation is localized with near-ceiling accuracy, and it competes with a visible marker.
- **Not shown:** that the gate-2 failure is a model incapacity rather than a property of this wording. Gate 2 tests one wording, and the next step is exactly one redesign. The reviewer notes that asking about "your interpretation" of prefilled assistant answers may invite a different judgement from asking about "the meanings expressed by these two recorded answers". A redesign should separate those possibilities in advance and keep genuine uncertainty cases. Removing the uncertainty option alone would not establish discrimination, since the 7B already never chooses it. Also not shown:
  - that model size causes the gate-1 difference, since the two models differ in much more than size;
  - anything about introspection, or about access to concept meaning.
- **Material exposure:** the screen material is now exposed through both models' outputs. It remains screen-only, and any wording redesign uses fresh gate-2 material.
