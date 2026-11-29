# Clear-syntax screen v1: Qwen 0.5B

The pinned 0.5B checkpoint failed the frozen clear-role screen: **0/12 complete pairs qualified**, against at least 10/12 overall and 3/4 in each construction category. Only 1/24 endpoints passed all four semantic and both yes/no margin checks. Pair and joint chance are unspecified. These are finite results on twelve authored pairs across three construction categories, with no population interval. The screen gives no introspection or historical-state result. [Protocol](../../syntax-screen-v1.md), [independent critique](../../reviews/syntax-v1-qwen05-result.md).

| Measure | NPZ | NPS | MVRR | Total / reference |
| --- | ---: | ---: | ---: | --- |
| Complete pairs qualified | 0/4 | 0/4 | 0/4 | 0/12; gate 10/12 and 3/4/category |
| Semantic endpoints passing all four views | 5/8 | 5/8 | 2/8 | 12/24; each signed margin >0.35 nats |
| Yes/no endpoints passing both views | 0/8 | 1/8 | 0/8 | 1/24; each signed margin >0.35 nats |
| Joint endpoints passing all six views | 0/8 | 1/8 | 0/8 | 1/24; gate implies at least 20/24 |
| Individual semantic views exceeding signed margin | 24/32 | 26/32 | 14/32 | 64/96; threshold-qualified proportion, chance unspecified |
| Individual yes/no views exceeding signed margin | 7/16 | 8/16 | 8/16 | 23/48; threshold-qualified proportion, chance unspecified |

Raw semantic margins favored the known person in 68/96 views and raw yes/no margins favored the known answer in 26/48 views, with exact ties counted as misses. There was one semantic tie and two yes/no ties. A binary forced guess has nominal 50% chance; this tied-margin tally is descriptive rather than a significance test. These views are correlated within passages and pairs; they are not 96 or 48 independent replications. Yes was favored in 30/48 yes/no branches, a response-preference diagnostic with no accuracy interpretation. Zero nats is equal raw support. The saved summary's `*_views_correct` fields mean exceeding the signed 0.35-nat margin, not plain forced-choice accuracy.

Yes/no qualification was a prominent contributor to failure, but semantic qualification also failed substantially. The conjunction of six margins and two opposing endpoints is deliberately strict; zero passing pairs does not mean zero syntactic information. Neither yes/no preference, answer priors, canonical-template heuristics, model capacity nor residual wording limitations are isolated as the causal explanation. The no-passage baselines remain descriptive and were not subtracted to rescue a decision.

All 36 planned outer rows and three nested repeats completed, without exclusions or a resource stop, at clean commit `954f4bc` on 29 November 2026. The three repeats had maximum absolute differences of 0 nats across all six raw margins, against the 0.002-nat bound. Runtime was 127.437 seconds against the 840-second cap. Peak private memory was 1.768 GiB and working set 1.527 GiB against the 6 GiB process cap; minimum available physical RAM was 13.622 GiB against the 4 GiB floor. The ordinary eager/sliding-window warning was retained in the console transcript; the pinned config disables sliding-window attention, and no rows were dropped.

The [manifest](manifest.json) records the pinned model/tokenizer/dependency and source/data/protocol/encoded-plan fingerprints, exact bytes, seed, precision, UTC attempt time, arguments and native template. The [summary](summary.json) retains every endpoint and pair assessment. The [artifact audit](audit.json) validated raw token sums/margins and causal indices against the complete tokenizer preflight layout, verified recorded hashes and reproduced the saved decision. It supports checked computational consistency, not general semantic validity. Byte-exact measured source is saved beside raw artifacts, and the current scorer must match its measured hash for reanalysis.

A later [independent source review](../../reviews/syntax-reducer-source-v1.md) reproduced a NaN-derived-metadata rejection gap. The writer already disallows NaN; no actual nonfinite output was found. An additional [strict audit](strict-audit.json) checked every numeric field in outer rows, nested repeats and supporting JSON, rejecting nonstandard constants and numeric overflow. All values were finite and the 0/12 decision was unchanged. The measured scorer, all outputs and all eligibility/threshold rules were preserved.

Raw events, encoded plan, source snapshots and console transcript remain at `D:/ic-data/syntax-v1-qwen05` and `D:/ic-data/syntax-v1-qwen05.log`. Event SHA-256: `6bf77b92ff18cadc018fd8d21617ad74a6a12b463572f6f502e366f2f7b79b9b`.

```powershell
python pilot/syntax/run_screen.py --audit D:/ic-data/syntax-v1-qwen05
python pilot/tests/audit_syntax_finite.py D:/ic-data/syntax-v1-qwen05
```

The predeclared failure branch was one [frozen larger-checkpoint comparison](../../syntax-screen-capacity-v1.md) on identical questions and criteria, explicitly exposed development material. That [comparison is now complete](../syntax-v1-qwen15/README.md) and also failed. It is not a fresh qualification set or a causal test of parameter count. Preserve both outcomes and stop checkpoint escalation; the [measurement reassessment](../../syntax-measurement-reassessment.md) governs the next diagnostic.
