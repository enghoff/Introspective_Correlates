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

The completed CPU pair used the passage “Mina found a bat. It was a wooden piece of sporting equipment used to hit baseballs.” It did not qualify under the frozen rule. The two primary donor assignments both gave the correct equipment answer on both final behavioral questions, with between-arm gaps of 0.74 and 0.12 nats, within the 2-nat limit. Across all nine correlated arms the final behavioral decision was correct. A single binary choice has a 50% guessing reference. The arms share one passage and give no population accuracy estimate.

The disagreements are more informative than final accuracy. Before the clue, the animal-donor arm's second behavioral margin was −0.24 nats, below the 0.35-nat absolute threshold for a usable preference. After the clue, the representation probe still favored the animal sense in that arm and in the clean and sham cases. The final signs therefore disagree even without a meaningful manipulation in the clean and sham. This could reflect inaccessible or lingering initial meaning, or poor transfer of the anchor readout from clear single sentences to the ends of two-sentence passages. The current evidence cannot distinguish those. The norm control shifted both early behavioral margins above +0.35 nats but did not reverse the joint classification. It provides an observed example of why behavior alone is insufficient for this protocol.

Overall, 0 of 1 completed CPU pairs qualified, and 7 of 8 planned pairs have no complete CPU row. The two questions and the arms are correlated. There is no population interval or theoretical chance value for the joint pair gate. The [full pair disposition](cpu-partial-summary.json) records checks and scores for all arms. Its analysis calls the frozen `assess_pair` on the only complete row, also checking pairwise token identity, in `E:/ic-data/p4-partial-analysis.py`.

## CUDA calibration passed

On the RTX 3070 with FP16 model inference, both readouts agreed with the known meaning on 11 of 12 passages across three families, matching the observed CPU count and exceeding the 10-of-12 gate. All nine controls and the exact passage ledger passed. The largest causal prefix discrepancy across the three calibration fixture arms was 0.0003753 nats against a null of zero and the 0.02-nat numerical ceiling. The sham's representation and label differences were zero in the recorded fixture. No population accuracy or precision-equivalence claim follows from these counts. Raw output is at `E:/ic-data/p4-v1-cuda-calibrated/events.jsonl`, SHA-256 `be52a9229f7ef845afe3e7e225a3ead62d3402d418359709f604b54bb4691373`. The [manifest](cuda-calibration-manifest.json), [summary](cuda-calibration-summary.json) and [independent review](../../reviews/p4-cuda-calibration.md) record the run and resource checks.

## Completed CUDA pilot

**Zero of eight planned matched pairs qualified across four word families.** One passage about a seal produced the intended two verified sense trajectories, and missed the confidence-comparability rule on one of two questions. The pilot identifies a case worth developing while falling short of the predeclared threshold for a report pilot. It measured semantic readouts, with all report questions deferred.

| Frozen check | Passed |
| --- | ---: |
| Donor arms favored opposite assigned senses before the clue on both readouts | 2/8 pairs, both from one initial prefix |
| Both donor arms converged on the correct final sense on both readouts | 3/8 pairs |
| Final behavioral log-odds gaps were at most 2 nats on both questions | 7/8 pairs |
| Clean and sham agreed with the correct late answer on both readouts | 4/8 pairs |
| Norm control chose the correct final meaning behaviorally | 8/8 pairs |
| Norm and clean did not produce opposite jointly measured early senses | 8/8 pairs |
| Individual donors for one sense did not produce opposite jointly measured early senses | 8/8 pairs |
| All seven checks | 0/8 pairs |

The two separately obtained late readouts gave the correct meaning in 15/16 donor-arm behavioral decisions and 10/16 representation decisions. Joint late correctness was 9/16 donor arms. Undecided classifications count in the denominator. The binary guessing reference is 50% for a single forced semantic choice. The joint rules have no specified chance model. The eight pairs share four independent word families and only one tested model revision. These counts and margins are descriptive, with no population interval.

### The wax-seal case

Both arms processed the same token sequence for “Kai examined the seal. It was the wax impression that kept an envelope closed.” One arm went from marine mammal to wax fastening. The other favored wax fastening at both boundaries. Each preference was supported by the ordinary behavioral questions and by the report-free representation readout. After the clue, both runs selected wax on both questions. Their final advantages for wax were 0.539 and 1.258 nats in the marine-mammal donor arm, compared with 2.563 and 2.164 nats in the wax donor arm. A zero-nat margin means equal relative support. The between-arm differences were 2.0234 and 0.9063 nats. The first missed the predeclared 2-nat limit by 0.0234. Every other frozen check passed on this pair. Its paired animal-ending sentence had the same verified early split but both late anchor probes favored wax, even while the final behavioral answers favored the animal.

Analogous late disagreement in clean and sham on four of eight pairs limits the inference. The representation readout was calibrated on clear single sentences. Clarified two-sentence passages and traces of earlier context may challenge it differently. Both readouts can also respond to the same transferred donor information. The observed wax trajectory establishes a bounded preference contrast. It leaves confidence matching, semantic-mechanism specificity and generalization open.

### Reproducibility

Clean execution checkout `9a331e6`. The pinned Qwen2.5-0.5B-Instruct revision ran in FP16 on Windows with the RTX 3070 and separate passing CUDA calibration. The complete history phase took 56.234 seconds at a batch size of one. The runner reserved a peak 1,080,033,280 GPU bytes, about 1.01 GiB, within the card's 8 GiB capacity. Windows working-set peak was 2,534,453,248 bytes, private allocation peaked at 4,588,277,760 bytes and free physical memory stayed above 5,012,107,264 bytes. The shared GPU lock was free at launch and exit, and external GPU usage was 656 MiB at both checks. The [manifest](cuda-histories-manifest.json) records environment, tokenization, seed, intervention timing, file fingerprints and commands. The [all-pair summary](cuda-histories-summary.json) was reproduced from eight unique raw rows at `E:/ic-data/p4-v1-cuda-complete/events.jsonl`, SHA-256 `a47c54a6efedd1948e9beb4d0575671377d78d6f5a3a1dfa64cbe7b867fdb605`. Verified that the natural tokens, diagnostic prompt tokens and target label IDs were identical across all arms at each matched boundary.

The [independent result review](../../reviews/p4-result-v1.md) found an important behavioral limitation. In the wax example the greedy next token was A in all eight early question/order combinations across the two donor arms. The animal-donor arm also chose A in all four late combinations. The directions above describe the answer logits averaged over two option orders. They do not establish order-invariant greedy answers. First clue token surprisal was 2.228 for the animal donor and 1.592 nats for the wax donor, a descriptive 0.636-nat difference on one token with no chance reference. Neither confidence nor surprisal has been matched experimentally.
