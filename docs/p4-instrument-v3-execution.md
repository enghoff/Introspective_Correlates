# P4 v3 CUDA calibration execution

Frozen before inference on 29 November 2026. The [v3 design](p4-instrument-v3-proposal.md) defines the scientific decision. This run asks whether the fixed readouts recover the sense attached to the queried referent across topic-matched passages. Run the one authored calibration and stop. Qualification permits design of a separate history manipulation. Failure ends this lexical redesign and triggers reconsideration of the syntax route. Self-report and confirmation trials are outside this batch.

## Inputs and decisions

Use the committed three-family ledger for *date*, *organ* and *racket*, and the corresponding independently verified rendered truth and anchor labels. The [truth audit](reviews/p4-v3-rendered-truth.md) covered all 36 paired positives and 24 anchors before model execution. Some answer variants specify more detail than the text. Inference concerns the intended sense under the frozen renderings. Lexical lookup with the fixed assignment syntax remains possible.

There are 78 score rows in the manifest. These comprise 27 neutral rows for three contexts and the three exact query-name variants in each family, 24 primary positives, 12 companion positives, 12 clue-only calls forming six replay checks, and three additional calls for the cross-phase replay checks. The 24 anchors fit one pair of prototype vectors per family and are separate from those score rows. The phase names and known sense are kept out of all model inputs. Store raw answer token IDs, causal scoring positions and token log probabilities, and raw probe cosines with the common coordinate fingerprint. Keep all rows, including unresolved ones.

A phase passes at five of six primary pairs or more with both senses jointly correct and all four raw paired gaps strictly above 0.70 nats. Also require at least three of four primary positives correct for every family, and two of three companion pairs with both arms jointly correct. A single binary sense decision has 50% chance. Joint and paired chance are unspecified. The six within-phase and three cross-phase replays must each agree within 0.002 nats on all four raw margins and within 0.002 units on the fixed probe score. Nothing after a limit stop is scored. A partial ledger remains an incomplete run and cannot satisfy these criteria.

## Execution and reproducibility

Use the staged Qwen2.5-0.5B-Instruct checkpoint pinned at `7ae557604adf67be50417f59c2c2f167def9a775`, its native tokenizer and chat template, four threads, FP16 model weights, eager attention, FP32 log probabilities and prototype arithmetic, and seed `1729`. Use deterministic PyTorch, disable TF32, and use fresh no-cache branches. Run only on the Linux CUDA environment after verifying available Windows memory of at least 6 GiB, WSL `MemAvailable` of at least 8 GiB, a free shared lock and existing card use below 1 GiB. Apply the eight-minute and 4.75 GiB aggregate cgroup limits. Samples at measurement boundaries enforce the WSL 4 GiB floor and shared-lock checks. Use the grant-specific launch cut-off and stop at a passage boundary if added GPU use reaches 2 GiB. The PyTorch allocator is additionally limited to 20% of the 8 GiB card.

The runner verifies clean tracked source and exact inputs before loading weights. The known-logit fixture checks the real causal scorer. The synthetic full ledger fixture exercises the gate with known outcomes and rejects shifted indices, changed cue tokens, wrong labels, omitted or duplicated rows, an alternative prototype coordinate, and a disturbed replay. The model-free audit reconstructs the gate from saved token scores and cosines and checks the saved fingerprints and decision.

```bash
python pilot/redesign/v3/run_calibration.py --audit /data/ic/logs/p4-v3-cuda-calibration
```

Run artifacts and logs live under `/data/ic/logs`. Preserve the frozen failure or pass and detailed review before selecting further work.
