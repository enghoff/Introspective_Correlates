# P4 v1 development results

## Calibration passed

The behavioral and representation readouts agreed with the known sense on 11 of 12 clear passages across three ambiguity families, against a frozen minimum of 10 of 12. By family the counts were bark 4/4, spring 4/4 and club 3/4. By sense index they were 6/6 and 5/6, meeting both subgroup gates. The individual sense choice has 50% guessing chance. There is no prespecified chance rate for joint agreement. These are counts on hand-written examples, with only three independent word families and no population interval.

The one unresolved club passage had behavioral margins −2.30 and +0.54 nats on the two question phrasings, relative to zero for equal preference. The representation readout favored the correct sense. That disagreement is included in the denominator.

All nine implementation checks passed. The clean and actual sham conditions gave indistinguishable recorded scores at the frozen tolerance of 0.0001. The first clue token's log probability agreed between the prefix and corresponding full-passage position to recorded precision under clean, sham and donor replacement. The intentionally shifted and mismatched hooks were rejected, as were equal prototypes and the wholesale inverted calibration labels.

Clean checkout `16c147b`, Windows CPU FP32, Qwen2.5-0.5B-Instruct revision `7ae557604adf67be50417f59c2c2f167def9a775`. The run took 52.187 seconds and peaked at 3,293,159,424 bytes of working set, with a minimum 6,187,380,736 bytes of free physical memory. [Manifest](calibration-manifest.json) records the tokenizer and template, versions, seed, patch timing, hashes and analysis command. The [replayable summary](calibration-summary.json) was verified against all thirteen raw records at `E:/ic-data/p4-v1-calibrated/events.jsonl`, SHA-256 `1539071da88d53c45f4196b352978f5f1220cd80a68937d7deae92d0d8870415`. Earlier attempts stopped before any scored rows due to the resource guard and a tokenizer boundary mismatch. Both are documented in the [protocol](../../pilot-protocol-v1.md).

## Interrupted CPU history batch

The FP32 batch wrote one complete pair before the guard stopped the process at 4,104,196,096 bytes of free physical memory, below the 4 GiB floor. The recorded working-set peak was 3,293,507,584 bytes. The one row was preserved without inspecting its outcome and is outside the completed-run denominator. Its raw file is `E:/ic-data/p4-v1-histories/events.jsonl`, SHA-256 `8a7fed281658e6616f0a03c3717d3a6ae90fa7aaefb66a81c49491ea59f0260e`. The separate CUDA profile was frozen before scoring on that device and requires its own passing calibration.

## Interrupted CUDA startup

The first CUDA calibration passed the GPU lock and load checks at startup, then reached the Windows memory floor before writing any calibration row. It started with 6.95 GiB free and stopped at 4,008,136,704 bytes free. The process peaked at 1,405,214,720 bytes of working set and 2,412,752,896 bytes of private allocation by that point. No CUDA score was read. The shared lock remained free and GPU usage returned to its starting level after the process exited. A retry needs more host-memory headroom.

### Reading an interrupted development run

With the batch stopped by the host-memory guard and the first GPU attempt also resource-stopped, apply the original pair rule to every complete row in the interrupted CPU run. There is one such row. Publish that row's disposition as an interim development result in the denominators one completed of eight planned. A qualifying row supports existence in its one passage. It does not by itself cross the two-family readiness gate. A nonqualifying row does not settle feasibility. Use the full frozen set for the next attempt regardless of this row's outcome, with no changes to the stimulus or scoring. Record independent criticism before claiming the result.
