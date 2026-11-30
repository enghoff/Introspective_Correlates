# Referent/payload development v1: calibration failed, closing the instrument

30 November 2026. **The frozen study ran validly and stopped at its calibration gate after 128 of 788 calls. Only 15 of 32 calibration prefixes passed the joint criterion, against at least 28 required.** The protocol's decision is `close_unqualified_instrument`, so no source, evaluation, causal-bridge, specificity or report calls were made.

The failure is entirely behavioural. The fixed block-24 readout put **32/32** fresh calibration prefixes in their host-relative class, with no unresolved readings (smallest |R| 0.557 against the 0.25 threshold). All 17 failures are margin failures. The model's next-token preference favoured " red" over " blue" in **62/64** diagnostic continuations; the other 2 were identical BF16 logits. Prefixes whose correct answer was red passed 15/16; prefixes whose correct answer was blue passed **0/16**. Introspection and self-report remain untested.

## Calibration criterion and counts

A clear calibration prefix passes jointly only if three things hold (protocol line 70):

- its readout R gives the host-relative class (FIRST when R ≥ +0.25, SECOND when R ≤ −0.25);
- both diagnostic continuations have an expected-host margin of at least 0.30 nats, where the margin is L = log p(red) − log p(blue), signed toward the host's colour;
- both continuations are covered, meaning red-plus-blue mass M ≥ 0.05.

The margin and mass conjunction has no specified chance probability.

| Requirement | Observed | Required |
|---|---|---|
| Joint prefixes | 15/32 | ≥ 28/32 |
| Per group (cal01–cal04) | 4, 4, 3, 4 of 8 | ≥ 6/8 each |
| Per reference class (FIRST, SECOND) | 8/16, 7/16 | ≥ 14/16 each |
| Per host-order × host-assignment cell | 4, 4, 3, 4 of 8 | ≥ 7/8 each |

## What drove the answers

The design crosses host order, colour assignment and referent, so effects on L separate cleanly (16 vs 16 prefixes each; nats; from the independent raw reconstruction):

| Effect on L | Suffix 1 (". His badge was") | Suffix 2 (". The person who waited had a badge that was") |
|---|---|---|
| Overall red offset (mean L) | +1.04 | +1.05 |
| First-mentioned person is red | +1.37 | +0.71 |
| Referent tracking (expected colour red vs blue) | +0.23 | +0.18 |
| Subject is the first-mentioned person | −0.09 | −0.21 |
| Name or identity main effects | ≤ 0.07 | ≤ 0.07 |

The model's colour preference is mostly a red offset plus a primacy preference for the first-mentioned person's colour, with weak tracking of the explicitly named referent. Within matched pairs that differ only in the referent, the expected-colour difference was positive in 13/16 pairs on suffix 1 (mean +0.23 nats) and 8/16 on suffix 2 (6 zero, mean +0.18). Only 2/16 and 1/16 pairs reached 0.60 nats. The answer therefore tracks the referent weakly rather than ignoring it. A last-colour heuristic is contradicted.

Red-plus-blue mass was small: median 0.116 on suffix 1 and 0.103 on suffix 2, with a minimum of 0.0511 against the 0.05 floor. " red" was the single most likely token in 17/32 suffix-1 branches and 0/32 suffix-2 branches, where " the" led in 29/32; " blue" never led. So the model **favoured** red over blue; it did not simply answer red.

The protocol's logical comparisons (line 68) on the 32 calibration prefixes:

| Rule | Prefixes it gets right | Sign agreement with the model (64 continuations, ties excluded) | Agreement with the observed pass marks |
|---|---|---|---|
| Fixed red | 16/32 | 62/64 | 31/32 |
| Fixed blue | 16/32 | 0/64 | not tabulated |
| First-mentioned colour | 16/32 | 32/64 | 17/32 |
| Last-mentioned colour | 16/32 | 30/64 | not tabulated |
| Ideal referent | 32/32 | not tabulated | not tabulated |

The observed 15/32 sits below every constant rule's 16/32. Its 15/16 and 0/16 split is one prefix short of fixed red.

**BF16 resolution.** Red and blue logits lie between 17.25 and 20.375, so L moves in steps of 0.125 nats. The 0.30-nat margin therefore acts as 0.375. The decision is robust to this: every blue-expected prefix has a branch at margin −0.375 or worse, and only one passing branch (cal01 o1h0i0, suffix 1, at 0.375) is within one step.

**Readout caveats.** In these clear prefixes the class is fully determined by a surface cue: whether the subject name repeats the first- or second-mentioned name. A shallow "which earlier name does this token repeat" feature would also score 32/32, and nothing here speaks to ambiguous pronoun hosts. R also carries a first-mentioned-colour shift of about +0.35 anchor units, 18% of the 1.96 class separation. By class, FIRST averages 1.03 when the first person is red and 0.65 when blue; SECOND averages −0.95 and −1.28. R is therefore not a pure referent coordinate, and the shift exceeds the bridge's 0.25 tolerance on donor-swap changes in R. The 50% two-colour sign baseline is not the right comparator for a fitted three-outcome readout; none was pre-specified, such as a label-permuted fit, so no chance value is claimed for the 32/32.

**Implication.** Calibration requires the answer and the readout to agree. On this template, without a chat template, Qwen2.5-1.5B's next-token colour preference does not reliably reflect even an explicitly named referent, because primacy and the red offset swamp it. The behavioural channel therefore cannot serve as ground truth here, and the instrument cannot qualify for the planned interchange bridge. The protocol fixed this branch in advance: "Failed calibration stops before source/evaluation calls, at 128 calls including fit … Neither failure permits tuning."

This closes the finite instance as a failed instrument. It does not test introspection or self-report. Because the bridge never ran, it also says nothing about whether past-only transplants carry a referent. The four calibration groups are now exposed. Whether the red offset is a lexical prior on " red" or a template artefact cannot be told apart, because there is no other colour pair or context-free control. These are 32 dependent prefixes from four authored groups of one template, so no population interval applies.

## Execution

This was the single window allowed by the owner-directed [resource amendment](../../referent-payload-resource-disposition-v2.md), launched at clean `80a528b00dad49af60373eba8d386f0164ac2fe3`. The Perception orchestrator held its heavy jobs for it.

| Step | Time (IST) | Measured | Requirement |
|---|---|---|---|
| Spot reading (1 of at most 2 for this hold) | 21:07:11.361 | 10,321,764,352 B (9.613 GiB) | ≥ 9.0 GiB |
| Readiness window | 21:07:11.369–21:07:41.398 | 61/61 samples 9.611–9.926 GiB available (10,320,166,912–10,657,726,464 B) | all ≥ 8.5 GiB |
| Readiness age at the pre-spawn check | | 0.110 s | ≤ 15 s |
| Launcher interval enclosing the child | 21:07:41.457–21:08:50.956 | exit 0, 69.5 s, not timed out, reaped; scoring 58.9 s | < 1,800 s |
| Minimum available memory during the child | | 6,585,344,000 B (6.133 GiB) | ≥ 4 GiB |
| Peak working set / sampled maximum private | | 3,877,224,448 B (3.611 GiB) / 3,980,849,152 B (3.707 GiB) | each < 6 GiB |

The wrapper exited 0, as recorded in the console exit file. The mandatory [combined adjudication](manifest.json), run before any edit to the amendment, exited 0 with an empty stderr; its exit code is retained. It ran the study's unchanged child audit, which reproduced `calibration_failed` at 128 calls. It then passed every external check:

- the receipt, commit and sources;
- all 61 samples at 8.5 GiB or above;
- the exact command and the 1,800 s timeout;
- the console digest;
- one spot reading, with 0 failed spots and a 0.008 s gap to the window;
- the reservation;
- an inventory containing only the two withheld windows' records, the preparation and analysis directories, and this attempt.

Orchestrator notice used for timing (verbatim):

> Your window is open: 9.81 GiB free at 15:36:51Z (21:06:51 IST), and no Perception Python process over 0.3 GiB is running on the laptop. Perception's heavy job has ended. I hold all heavy Perception work off the laptop until 16:17Z (21:47 IST), or until you report done, whichever is first.

No off-log memory reading was taken between the freeze and the launch; that statement is not digest-bound. **Logged deviation:** the amendment says to run in the foreground; the single invocation ran as a tracked background task of this session, because its 30-minute cap exceeds a foreground tool call. It was attended and not detached, no other invocation ran, and validity is unaffected. The log's "Sliding Window Attention" warning is spurious: transformers 4.51.3 prints it from the window size alone, while sliding is applied only when `use_sliding_window` is true, and it is false here.

## Provenance

- **Model:** Qwen/Qwen2.5-1.5B-Instruct, revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, with digest-verified files.
- **Run settings:** CPU (Intel64 Family 6 Model 189), BF16, eager attention, 4 threads, seed 1729, no cache.
- **Software:** Python 3.12.10, torch 2.6.0+cpu, transformers 4.51.3, safetensors 0.5.3, tokenizers 0.21.1, on Windows 11 10.0.26300.
- **Raw outputs:** 42,265,794 B, kept outside git at `D:/ic-data/referent-payload-v1-qwen15-resource2`. The [manifest](manifest.json) lists every digest.
- **Analysis command:** `D:/ic-data/venv/Scripts/python.exe -B pilot/reference/adjudicate_referent_v1_resource2.py --audit D:/ic-data/referent-payload-v1-qwen15-resource2 --manifest-sha256 a8c3fe1fd26654a7b03ec996ab1bdb16e5cf9c1fd0f4cd99fce4e6b995ffadc2`.
- **Decomposition and effects:** independently reconstructed from the raw tensors by the reviewer's [recon.py and analyze.py](../../reviews/referent-payload-result-v1-scripts/). Run `D:/ic-data/venv/Scripts/python.exe -B docs/reviews/referent-payload-result-v1-scripts/recon.py SCRATCH_DIR`, then `analyze.py SCRATCH_DIR`.

The [fresh independent raw result review](../../reviews/referent-payload-result-v1.md) reproduced every count from the raw tensors and found no validity-critical defect. It corrected the interpretation above.
