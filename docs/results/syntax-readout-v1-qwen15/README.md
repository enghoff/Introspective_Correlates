# Response-readout diagnostic: completed bounded batch

The fixed diagnostic closes its response-format route: likelihood recovered **2/6 complete pairs** and the fixed generation interface **0/6**, below the >=5/6 coverage required for either follow-up qualification branch. Pair and generated-interface chance are unspecified. These are six authored lexical pairs in three reused construction categories, not independent new ambiguity families; no population interval is justified. This is an instrument/interface outcome, not evidence that generation lacks comprehension or that likelihood is generally superior. [Frozen protocol](../../syntax-readout-diagnostic-v1.md), [result criticism](../../reviews/syntax-readout-result-v1.md).

The critical limitation is coverage: **all 24 semantic generations were unresolved by the frozen parser**. Twenty-three terminated with EOS but used complete event sentences outside the permitted actor-only/`It was {actor}` forms; one reached the twelve-token cap. For example, `The farmer lifted the basket.` is outside the allowed response grammar. We retain it as unresolved; we do not adapt the parser or retroactively grade such sentences. Thus the zero generation-pair count cannot estimate semantic generation accuracy or establish a substantive semantic disadvantage.

| Matched primary measure | Likelihood | Fixed generation interface | Reference / scope |
| --- | ---: | ---: | --- |
| Correct unique questions | 38/48 | 19/48 | Generation also 5/48 wrong and 24/48 unresolved |
| Correct semantic questions | 19/24 | 0/24 resolved; 24/24 unresolved | Likelihood is binary raw choice; generation semantic accuracy unidentified |
| Correct yes/no questions | 19/24 | 19/24 | All 24 generated yes/no answers resolved; choices agree exactly |
| Four-question complete endpoints | 6/12 | 0/12 | Chance unspecified for compound conjunction |
| Complete pairs | 2/6 | 0/6 | Follow-up branches require >=5/6 plus their specified conditions |

Nominal chance is 50% for a binary forced guess; it is not the chance of an unresolved generation or a complete endpoint/pair. The 48 views are dependent within endpoints, pairs and construction categories. The yes/no agreement is a descriptive within-question comparison, not 24 independent replications. Yes was preferred in 15/24 generated yes/no branches, a preference count rather than accuracy. There were no likelihood ties among the 48 primary choices. The full nine-cell correctness tables by category/question type are retained in the [summary](summary.json).

Likelihood complete-pair counts were NPZ 1/2, NPS 1/2 and MVRR 0/2; generation was 0/2 in each category. The secondary unchanged six-view >0.35-nat margin conjunction passed on 5/12 endpoints and 2/6 pairs. It remains descriptive and does not qualify the historical instrument. There were no generation-only correct-question recoveries under the fixed parser. Most cross-interface differences were unresolved semantic outputs, so they cannot discriminate absence of semantic knowledge from response-format/extraction mismatch. Neither likelihood nor yes/no was perfect, and the diagnostic does not isolate the historical failure's cause.

All twelve outer rows and three nested endpoint repeats completed at clean commit `6e78174c6669520c8387d4d895e01989d28d5732`, without exclusions or resource interruption. All three replay maxima were 0 nats with identical generated tokens, against the 0.002-nat bound. All first-step candidate log probabilities matched the original candidate-scoring forwards exactly (maximum difference 0 nats). The [artifact audit](audit.json) reconstructed decoded text from the pinned tokenizer, validated finite values, token layouts, known-candidate/argmax consistency and executing source identities, and reproduced the saved decision. This supports checked computational consistency, not semantic instrument validity.

Guarded runtime including hash/model-load work was 345.078 seconds against the 840-second cap. Minimum available RAM was 8.516 GiB against the 4-GiB floor; peak private memory 3.721 GiB and working set 3.611 GiB against the 6-GiB process cap. The wrapper [exit record](exit.json) records PID 33536, UTC start/end and terminal exit 0; it is completed, not an active worker. The retained eager/sliding-window warning is the same implementation warning seen in earlier runs; the pinned config disables sliding-window attention and no rows were dropped.

The [manifest](manifest.json) retains model/tokenizer/source/data/protocol/encoded-plan identities, native template, packages, seed, precision, device, arguments and resources. [Diagnostics](diagnostics.json) retain EOS/cap counts and the first-step comparison maximum. Raw outputs, exact source snapshot and encoded plan remain at `D:/ic-data/syntax-readout-v1-qwen15`; console and exit JSON are adjacent. Event SHA-256: `2065936b5fe8288706404b9df961e6ec83d258fb2a6fe0ff5e4895048b4290e0`.

```powershell
D:/ic-data/venv/Scripts/python.exe pilot/syntax/run_readout.py --audit D:/ic-data/syntax-readout-v1-qwen15
```

Keep the frozen route closure and exposed materials. No parser rescue, further syntax prompt tuning, model ladder, probe, history, self-report or confirmation evaluation follows from this batch. Next, prepare the separately scoped predictive-syntax mechanism benchmark specified by the failure branch, while retaining the unmet semantic-comprehension and reporting gates. The project's original causal-introspection aim is unchanged.
