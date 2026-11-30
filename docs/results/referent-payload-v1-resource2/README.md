# Referent/payload development v1: calibration failed, closing the instrument

30 November 2026. **The frozen study ran validly and stopped at its calibration gate after 128 of 788 calls. Only 15 of 32 calibration prefixes passed the joint criterion, against at least 28 required.** The protocol's decision is `close_unqualified_instrument`, so no source, evaluation, causal-bridge, specificity or report calls were made.

The failure is entirely behavioural. The fixed block-24 readout put **32/32** fresh calibration prefixes in their correct host-relative class (two-class sign chance 50%). The model's next-token answer, however, favoured "red" over "blue" in **62/64** diagnostic continuations, and the other two were exact ties. Prefixes whose correct answer was red passed 15/16; prefixes whose correct answer was blue passed **0/16**.

This is a failed instrument, not a test of the introspection hypothesis. Introspection remains untested.

## Calibration criterion and counts

A clear calibration prefix passes jointly only if three things hold (protocol line 70):

- its readout R gives the host-relative class (FIRST when R ≥ +0.25, SECOND when R ≤ −0.25);
- both diagnostic continuations have an expected-host margin of at least 0.30 nats, where the margin is L = log p(red) − log p(blue), signed toward the host's colour;
- both continuations are covered, meaning red-plus-blue probability mass M ≥ 0.05.

The margin and mass conjunction has no specified chance probability.

| Requirement | Observed | Required |
|---|---|---|
| Joint prefixes | 15/32 | ≥ 28/32 |
| Per group (cal01–cal04) | 4, 4, 3, 4 of 8 | ≥ 6/8 each |
| Per reference class (FIRST, SECOND) | 8/16, 7/16 | ≥ 14/16 each |
| Per host-order × host-assignment cell | 4, 4, 3, 4 of 8 | ≥ 7/8 each |

Decomposition, reconstructed from `derived.json` and the ledger:

| Component | Count | Comparison |
|---|---|---|
| Readout class correct | 32/32 | 50% two-class sign baseline |
| Coverage (M ≥ 0.05), both suffixes | 64/64 continuations (minimum M 0.051) | all required |
| Diagnostic L > 0 (red favoured) | 62/64 (the other 2 are L = 0.000); median 1.19 nats, range 0.00–2.13 | — |
| Both host margins ≥ 0.30, red-expected prefixes | 15/16 | — |
| Both host margins ≥ 0.30, blue-expected prefixes | 0/16 | — |

The pass marks follow the expected colour, not the referent or the host order. That pattern is a fixed-colour answer bias of the model's behaviour on this template. The readout separated the host-relative referent on fresh groups, but calibration requires the behavioural answer and the readout to agree. A readout that tracks the referent while the answer ignores it cannot qualify as an instrument for the planned interchange bridge. The protocol fixed this branch in advance: "Failed calibration stops before source/evaluation calls, at 128 calls including fit … Neither failure permits tuning."

Limits:

- These are 32 dependent prefixes from four authored groups of one template, so no population interval applies.
- The readout's 32/32 is a supporting observation, not a qualification: calibration is a conjunction, and the readout is not ground-truth internal meaning.
- The red preference fits a colour-token prior. The study does not test that or any other cause, and the template and colour words are fixed.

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

No off-log memory reading was taken between the freeze and the launch; that statement is not digest-bound. The run used a single invocation, executed as a tracked background task of this session because its 30-minute cap exceeds a foreground tool call. It was not detached, and no other invocation ran.

## Provenance

- **Model:** Qwen/Qwen2.5-1.5B-Instruct, revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, with digest-verified files.
- **Run settings:** CPU (Intel64 Family 6 Model 189), BF16, eager attention, 4 threads, seed 1729, no cache.
- **Software:** Python 3.12.10, torch 2.6.0+cpu, transformers 4.51.3, safetensors 0.5.3, tokenizers 0.21.1, on Windows 11 10.0.26300.
- **Raw outputs:** 42,265,794 B, kept outside git at `D:/ic-data/referent-payload-v1-qwen15-resource2`. The [manifest](manifest.json) lists every digest.
- **Analysis command:** `D:/ic-data/venv/Scripts/python.exe -B pilot/reference/adjudicate_referent_v1_resource2.py --audit D:/ic-data/referent-payload-v1-qwen15-resource2 --manifest-sha256 a8c3fe1fd26654a7b03ec996ab1bdb16e5cf9c1fd0f4cd99fce4e6b995ffadc2`.
- **Decomposition:** recomputed from `derived.json`, `ledger.json` and `summary.json` with the inline script recorded in the manifest.

A fresh independent raw result review is pending.
