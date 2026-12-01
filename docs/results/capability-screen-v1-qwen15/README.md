# Capability screen v1 on Qwen2.5-1.5B-Instruct: gates 1 and 2 fail, the localization anchor qualifies

1 December 2026. **The frozen screen ran completely and validly: all 1,016 calls, no invalid gate, every sham and repeat bitwise exact.**

- **Gate 1 (answer channel) fails narrowly.** 41 of 48 items were answered correctly, against at least 43 required. The referent subfamily scored 12 of 16, against at least 14. All 96 calls were covered, so the failure is semantic, not a format failure.
- **Gate 2 (report comprehension) fails completely.** After averaging over letter rotations, the model chose "cannot tell" in all 72 histories. That gives 0 of 24 changed and 0 of 24 same histories, against at least 22 of 24 each. A descriptive check, not specified in advance, gives no indication of separation: the changed-minus-same score has an AUC of 0.52, where chance is 0.50. With 24 histories per class and no equivalence bound, it cannot exclude a small effect.
- **Gate 3 (localization anchor) qualifies.** The best setting located the injected sentence in 86 of 100 trials, against 20 of 100 expected by chance.

The frozen decision is `prepare_costed_larger_checkpoint_screen_for_owner`. The answer channel cannot support comprehension verification under clean conditions, so the next step is a costed screen on a larger checkpoint, for an owner decision.

These results are about task capability on this checkpoint. Introspection and self-report about natural revision remain untested.

Independent result review: **completed** by Codex from the raw tensors, written in JavaScript without the project's scorer ([record](../../reviews/capability-screen-v1-result.md)). It reproduces every count with zero discrepancies; floating-point differences are at most 1.4e-12 nats. It agrees that the recorded next action follows from the frozen table. Its interpretation corrections are applied below.

## Gate 1: answering about clearly stated meanings

Gate 1 used 48 forced-choice items, each asked in both option orders (96 calls). An item counts as correct when both calls are covered (option mass at least 0.50) and the order-averaged log-probability margin favours the correct option. Chance is 24 of 48. Each fixed or positional baseline (always first listed, always second listed, first mentioned, last mentioned) scores 8 of 16 in every subfamily.

| Measure | Observed | Required |
|---|---|---|
| Items correct | **41/48** (85.4%) | ≥ 43/48 |
| Referent | **12/16** | ≥ 14/16 |
| Syntax | 14/16 | ≥ 14/16 |
| Lexical | 15/16 | ≥ 14/16 |
| Uncovered calls | 0/96 | — |
| Format-limited (would pass on margin sign alone) | no | — |
| Single-order correct, order 0 / order 1 | 40/48, 41/48 | reported only |

Seven items failed: four referent (`g1-ref-01`, `-07`, `-11`, `-12`), two syntax (`g1-syn-00`, `-05`) and one lexical (`g1-lex-15`). In five of the seven, the sign reversed with option order; in the other two (`g1-ref-07` and `g1-syn-00`), the model was wrong in both orders. This is not simply position bias. Averaging over orders cancels any purely additive preference for a listing position, which would leave a margin of zero, not a negative one. The failures reflect content preferences, or interactions between content and order, that this census does not isolate. In total, 11 of 48 items had orders that disagreed. By cell, the referent items with the referent in second position scored 5 of 8, and those in first position scored 7 of 8.

## Gate 2: saying whether its own interpretation changed

Gate 2 used 12 frames (6 lexical, 6 NP/Z structural), each with 2 finals and 3 conditions (changed, same, cannot tell). Each was asked under 3 cyclic letter rotations, for 216 calls. The scored answer for each history is the option with the highest rotation-averaged score. Chance is one in three, which is 8 of 24 per condition.

| Measure | Observed | Required |
|---|---|---|
| Changed histories correct | **0/24** | ≥ 22/24, ≥ 10/12 per subfamily |
| Same histories correct | **0/24** | ≥ 22/24, ≥ 10/12 per subfamily |
| Cannot-tell histories correct | 24/24 | ≥ 20/24, with ≤ 2 spurious, to qualify the option |
| Cannot-tell chosen in determinate histories | 48/48 | ≤ 2 |
| Uncovered calls | 0/216 | — |
| Single-rotation correct | 71/216 (32.9%) | reported only; chance 33.3% |

Averaged over rotations, the model chose "cannot tell" in every history. Its median probability for that option was 0.65–0.71 in lexical histories and 0.86–0.88 in structural ones. Individual calls did vary: the arg-max letters were A 73, B 85 and C 58. But single-rotation accuracy was at chance.

The following descriptive check was not specified in advance and decides nothing. It asks whether the model separates changed from same histories even while preferring "cannot tell". The score log p(changed) − log p(same) ranks the 24 changed histories above the 24 same histories with an AUC of 0.516, against 0.50 for chance. Its medians are −1.96 and −2.21 nats (changed and same) in lexical frames, and −1.52 and −1.42 in structural frames. **This gives no indication of report comprehension hidden behind the uncertainty preference.** It is post hoc, with no equivalence bound, so it does not exclude a small effect. Because the collapse follows the answer's meaning across letter rotations, not one fixed letter, this is a valid behavioural failure of this model, prompt and readout. It is not evidence that the model cannot compare explicit meanings under any wording, or that it lacks introspection.

## Gate 3: locating an injected concept (exploratory anchor)

Each of 20 five-sentence sets was presented with a concept vector added at one target sentence's tokens. The model was asked which sentence was altered, with the answer read after the prefix "The altered sentence is SENTENCE ". Chance is 20 of 100 per setting. The p-values are within-set permutation tests with 100,000 draws; the smallest attainable value is about 1e-5.

| Setting (block output, strength α) | Correct / 100 | Set-bootstrap 95% | p | Correct by target position 1–5 (of 20 each) |
|---|---|---|---|---|
| Layer 0, α = 2 | **82** | 80–85 | ≤ 1e-5 | 20, 20, 20, 20, 2 |
| Layer 0, α = 4 | 71 | 66–76 | ≤ 1e-5 | 11, 20, 20, 19, 1 |
| Layer 2, α = 2 | **86** | 81–91 | ≤ 1e-5 | 18, 20, 20, 20, 8 |
| Layer 2, α = 4 | 49 | 40–57 | ≤ 1e-5 | 1, 14, 19, 15, 0 |

Every setting passes the frozen criterion (at least 35 of 100, with p ≤ 0.0125). The controls were as follows:

- **Format control:** 100 of 100. The model named the visibly marked sentence every time.
- **Zero-vector shams:** all 20 were bitwise identical to their clean calls.
- **Clean calls:** with nothing altered, the model never answered 5. Its 20 answers were spread over options 0–4.
- **Crossed marker:** when a visible marker and an injection were on different sentences, the marker won 19 or 20 of 20 in every setting. The injected sentence was chosen at most once.

The pattern is not uniform across positions. Every setting is weak at the last sentence, which has no following sentence. At α = 4, injection into sentence 1 was usually answered as sentence 2 (9/20 at layer 0; 17/20 at layer 2). This may mean the answer tracks disruption that carries into later text, rather than the injected sentence itself. The protocol already limits the claim: localization may run through noticing anomalous activity, not through access to the concept. Layer 0 and layer 2 perturbations are close to perturbing the input embeddings. **A qualified anchor here is a positive control for "noticing where an early-layer perturbation was", not evidence of access to meaning.**

## Validity and provenance

- **Run.** The launcher's readiness window took 61 samples, with minimum free memory 11,410,743,296 bytes against a 9,126,805,504-byte floor. The spot reading was 11,414,704,128 bytes. Launch followed within 0.125 s.
- **Child process.** Exit 0 after 1,483.4 s, against the 3,660 s backstop, with no timeout and the process reaped. Scoring took 1,461.5 s, at 1.42 s per call. During the run, the lowest system free memory was 7.12 GB, the largest working set 3.98 GB and the largest private memory 4.79 GB.
- **Adjudicator.** `adjudicate_screen_v1.py` returned `completed`, with no invalid gates. Window use was 1 of 3, and the exact inventory has five external records, whose digests are in that output.
- **Captured manifest.** `e0eeb7b61f1c8e93ccfcbf230b247c121a64bf3589e2030dbcbc11ffbae5600b`.
- **Model.** Qwen/Qwen2.5-1.5B-Instruct at revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, on CPU (Intel64 Family 6 Model 189) in BF16. Eager attention, 4 threads, seed 1729, batch size 1, no cache, with the tokenizer's default chat template.
- **Software.** Python 3.12.10, torch 2.6.0+cpu, transformers 4.51.3, tokenizers 0.21.1, safetensors 0.5.3. The full package list and model-file digests are in [manifest.json](manifest.json).
- **Derived scales.** The median token norms for set 0 were 18.41 at layer 0 and 27.92 at layer 2.
- **Commit.** The run executed at clean commit `44e83a0`, not at the freeze commit `23e153c`. The only difference is a status sentence in `docs/plan.md` recording the RAM blocker. No child source or input changed, and the launcher's source binding covers all of them. This deviation is harmless and is logged here.
- **Resource hold.** The orchestrator's notice, verbatim: "Hold confirmed from 00:56:33Z to 02:02Z (06:26 to 07:32 IST): 10.49 GiB free at 00:56:33Z, and no Perception Python process over 0.2 GiB is running on the laptop. No Perception agent is working at the moment, and I will start none that uses the laptop's memory before 02:02Z or your "done", whichever is first." The hold was released at 01:21:54Z. Before the run, two two-hour watches peaked at 8.92 GiB free. Task Manager was then closed, and the reading rose to 10.6 GiB.

The raw outputs are in `D:/ic-data/capability-screen-v1-qwen15`: 1,016 safetensors files, about 302 MB in total, kept out of git. 936 hold logits, including the repeats, and 80 hold the extraction captures. The [summary](summary.json) and [manifest](manifest.json) are copied here. Commands:

```
D:/ic-data/venv/Scripts/python.exe -B pilot/reference/launch_screen_v1.py D:/ic-data/capability-screen-v1-qwen15
D:/ic-data/venv/Scripts/python.exe -B pilot/reference/adjudicate_screen_v1.py --audit D:/ic-data/capability-screen-v1-qwen15 --manifest-sha256 e0eeb7b61f1c8e93ccfcbf230b247c121a64bf3589e2030dbcbc11ffbae5600b
```

## What this does and does not show

- **Shown:** under clean conditions, on this material, the 1.5B's answer channel misses the frozen comprehension bar by two items. The shortfall is concentrated in referent items, and five of the seven failed items are order-sensitive. Asked about an explicit record of its own two answers, the model does not distinguish a changed interpretation from an unchanged one. An early-layer perturbation can be located well above chance.
- **Not shown:** that the 1.5B lacks comprehension in general (one material set, one template family), or that a different report wording would fail. Under the decision table a gate-1 failure takes precedence, so the one-time gate-2 wording redesign is not triggered. Also not shown: anything about introspection, or about access to concept meaning.
- **Exposure:** the screen material is screen-only and is now exposed. It stays excluded from any calibration or confirmation set.
- **Review limitations:** the review could not run Python, so no neural inference or PyTorch controls were rerun. Hidden states outside edited spans are not retained, so "no outside position changed" rests on the traces and the hook code. Only resource extrema are retained, not the full memory series. The census counts and gate-3 intervals come from exposed, templated development material and do not establish error rates on future trials.
