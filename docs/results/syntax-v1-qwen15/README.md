# Clear-syntax screen v1: fixed Qwen 1.5B comparison

The larger pinned checkpoint also failed: **0/12 complete pairs qualified**, against the frozen requirement of at least 10/12 overall and 3/4 in each construction category. The 0.5B reference likewise qualified 0/12. Joint endpoints increased from 1/24 to 5/24 on the same exposed material, but neither checkpoint qualified a usable instrument. Joint/paired chance is unspecified. These finite counts cover twelve authored pairs in three construction categories; no population interval is warranted. No histories, self-reports or confirmation material were evaluated. [Frozen comparison](../../syntax-screen-capacity-v1.md), [result critique](../../reviews/syntax-capacity-v1-result.md).

| Measure | NPZ | NPS | MVRR | Total / reference |
| --- | ---: | ---: | ---: | --- |
| Complete pairs qualified | 0/4 | 0/4 | 0/4 | 0/12; gate 10/12 and 3/4/category |
| Semantic endpoints passing all four views | 6/8 | 4/8 | 3/8 | 13/24; each signed margin >0.35 nats; reference 12/24 |
| Yes/no endpoints passing both views | 3/8 | 3/8 | 3/8 | 9/24; each signed margin >0.35 nats; reference 1/24 |
| Joint endpoints passing all six views | 3/8 | 2/8 | 0/8 | 5/24; reference 1/24 |
| Semantic views exceeding signed margin | 26/32 | 23/32 | 18/32 | 67/96; reference 64/96; threshold-qualified chance unspecified |
| Yes/no views exceeding signed margin | 11/16 | 11/16 | 11/16 | 33/48; reference 23/48; threshold-qualified chance unspecified |

Raw margins favored the known person in 70/96 semantic views and the known answer in 35/48 yes/no views, without exact ties. The corresponding reference tallies were 68/96 and 26/48, counting ties as misses. Single binary forced-choice chance is nominally 50%; these correlated views are descriptive tallies, not independent replications or a significance test. Yes was preferred in 29/48 branches, a response preference rather than accuracy. The summary's `*_views_correct` fields denote the 0.35-nat threshold, not raw accuracy.

Ten of twelve pairs passed the raw semantic contrast diagnostic, compared with seven of twelve in the reference. This does not independently corroborate the endpoint checks: if both semantic endpoints exceed their signed 0.35-nat bounds, their truth-oriented difference necessarily exceeds 0.70 nats. No pair passed both joint endpoints. Semantic and yes/no conjunctions both remain limitations; the comparison does not isolate response format, wording, precision, capacity or parameter count as the cause.

All 36 outer rows and three nested repeats completed at clean commit `6b5f2fb4f9aa4ca2b617314f9ba7a3b12fbf0782`. All three repeats differed by 0 nats across their six raw margins, against a 0.002-nat bound. Runtime was 305.953 seconds against the 840-second cap. Peak private memory was 3.748 GiB and working set 3.620 GiB against the 6 GiB process cap; minimum free physical memory was 11.931 GiB against the 4 GiB floor. No exclusions or resource stop occurred. The completed runner returned its qualification-failure exit, with a complete manifest and summary; this was not an interrupted execution.

The [manifest](manifest.json) identifies model revision, weight/tokenizer hashes, native template, exact dependencies, source/data/protocol and encoded-plan fingerprints, seed, device, precision and arguments. Tokenizer files and encoded plan match the reference. Byte-exact measured source remains beside raw artifacts. The [strict audit](strict-audit.json) rejected nonfinite values before invoking the unchanged measured reducer, checked token scores/indices against the complete preflight, and reproduced the [saved summary](summary.json). All 28,067 event, 22,747 encoded-plan, 292 summary and eight manifest numeric values were finite. This supports computational consistency, not semantic validity. The [later integrity correction](../../reviews/syntax-reducer-source-v1.md) changed no inference, scoring criterion or retained decision.

Raw artifacts remain at `D:/ic-data/syntax-v1-qwen15`, with console transcript at `D:/ic-data/syntax-v1-qwen15.log`. Event SHA-256: `57ece2e23bfe557266d675cec63664f951ea78e1553934109495e31407e0d013`.

```powershell
python pilot/tests/syntax_finite_fixture.py
python pilot/tests/audit_syntax_finite.py D:/ic-data/syntax-v1-qwen15
```

The predeclared comparison is complete. Stop the checkpoint ladder and reassess the task/instrument before another redesign. A prospective diagnostic must discriminate explanations on fresh material and cannot retroactively qualify this failed screen. See the [measurement reassessment](../../syntax-measurement-reassessment.md).
