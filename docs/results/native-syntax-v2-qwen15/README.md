# Native predictive v2: fixed proxy stopped

Only **2/8 lexical sets** qualified against >=6/8 required; NPZ **2/4** and NPS **0/4**, against >=3/4 in each. Compound gate chance is unspecified. These eight authored sets span two reused categories and dependent variants; no population confidence interval is claimed. This closes the fixed native proxy, with no continuation-token search or new model ladder. It does not establish absent syntax, comprehension, revision reporting or introspection.

The complete batch ran at clean `0ce09c8` with 28 outer prefixes plus four repeats (32/32 calls), terminal exit 0. Guarded runtime was 24.015 seconds against 840 seconds; launcher wall time was about 28 seconds including startup. Peak private usage 4,083,937,280 bytes and working set 3,963,035,648 bytes remained below 6 GiB; minimum system free 8,990,547,968 bytes exceeded 4 GiB. The inherited eager-attention sliding-window warning is retained in the console; the independent reviewer verified the retained config has `use_sliding_window=False`, so the warning alone is not a demonstrated fault.

The independent launch record captured original manifest SHA256 `a9cb65f8256707f6b462116e37dcf5a305ca4b983c55a8cc06799bc41f4461e3`; runner output matched it. The production audit against that digest checked all 32 full BF16 projections/FP64 vectors and reproduced the fixed decision. Maximum outer-row normalization residual was 4.365952044338428e-14 nats against 1e-5 nats; all four full-vector repeats differed by zero nats against <=0.002 nats. Internal consistency and an original digest bind saved bytes; they do not independently prove the claimed model computation. Raw tensors, encoded inputs, exact source snapshot, events and adjacent console/exit/audit remain under `D:/ic-data/native-syntax-v2-qwen15`.

Of 20 clear prefixes, 17/20 met the signed >0.35-nat magnitude/direction criterion, 16/20 met >=5% unconditional target-pair mass, and 14/20 met both. These are dependent criterion counts, not 20 independent accuracy trials; criterion chance is unspecified. Choosing one of two labeled targets by forced guessing has nominal 50% chance, which is not the mass-qualified gate baseline.

NPZ non-GP comma-free rows met both criteria on 2/4 versus 4/4 comma-cued counterparts. Artisan and gardener changed from wrong-direction +3.375/+2.625 nats to -2.375/-3.3125 nats with a comma. Their failed comma-free variants disqualified the whole sets as frozen. This contrast is compatible with punctuation repair and local lexical effects, not absence of syntax. All four NPS GP rows failed mass: the target-pair probabilities ranged 0.0492% to 1.6268% versus 5% required; historian also missed direction (-0.25 nats). No alternative tokens replace these fixed candidates after output. The independent reviewer also decoded the gardener comma-prefix's top alternative as `hog`, allowing `hedge` + `hog`: token-span stability does not establish a completed word or unique parse. Its fixed pair still qualified at 8.8558% mass; this limitation does not change the prespecified score.

## Every planned prefix

Margins are log P(punctuation) minus log P(` was`) in nats. Target-pair mass is unconditional percentage of the full vocabulary. GP eligibility requires >+0.35 nats, non-GP <-0.35 nats, and clear-row pair mass >=5%. Ambiguous rows are descriptive, with no correctness/eligibility contribution.

| Prefix | Margin (nats) | Pair mass | Eligible |
|---|---:|---:|---|
| npz-artisan/gp | 10.0000 | 66.2472% | yes |
| npz-artisan/non_gp | 3.3750 | 34.9728% | no |
| npz-artisan/comma_non_gp | -2.3750 | 10.5822% | yes |
| npz-artisan/ambiguous | 8.9375 | 18.5836% | descriptive |
| npz-technician/gp | 13.1875 | 15.2804% | yes |
| npz-technician/non_gp | -3.2500 | 20.8869% | yes |
| npz-technician/comma_non_gp | -4.6250 | 24.2630% | yes |
| npz-technician/ambiguous | 10.7500 | 56.4637% | descriptive |
| npz-merchant/gp | 8.0625 | 46.2894% | yes |
| npz-merchant/non_gp | -3.5000 | 22.6114% | yes |
| npz-merchant/comma_non_gp | -3.6250 | 24.1723% | yes |
| npz-merchant/ambiguous | 9.8125 | 20.9110% | descriptive |
| npz-gardener/gp | 13.3125 | 64.5723% | yes |
| npz-gardener/non_gp | 2.6250 | 29.8276% | no |
| npz-gardener/comma_non_gp | -3.3125 | 8.8558% | yes |
| npz-gardener/ambiguous | 14.1875 | 80.9077% | descriptive |
| nps-poet/gp | 5.6250 | 1.4650% | no |
| nps-poet/non_gp | -8.6250 | 36.0621% | yes |
| nps-poet/ambiguous | -3.5000 | 15.6113% | descriptive |
| nps-inspector/gp | 4.9375 | 1.6268% | no |
| nps-inspector/non_gp | -9.1250 | 12.2213% | yes |
| nps-inspector/ambiguous | -6.3125 | 17.2871% | descriptive |
| nps-architect/gp | 3.1875 | 0.5104% | no |
| nps-architect/non_gp | -9.6250 | 13.9017% | yes |
| nps-architect/ambiguous | -3.2500 | 10.7535% | descriptive |
| nps-historian/gp | -0.2500 | 0.0492% | no |
| nps-historian/non_gp | -10.5625 | 32.9812% | yes |
| nps-historian/ambiguous | -1.8750 | 3.4360% | descriptive |

## Reproduction and limits

```powershell
$env:OMP_NUM_THREADS='4'
$env:MKL_NUM_THREADS='4'
$env:OPENBLAS_NUM_THREADS='4'
D:/ic-data/venv/Scripts/python.exe pilot/syntax/run_native_v2.py --audit D:/ic-data/native-syntax-v2-qwen15 --manifest-sha256 a9cb65f8256707f6b462116e37dcf5a305ca4b983c55a8cc06799bc41f4461e3
```

Use the measured checkout/actual source bytes for reanalysis. Source/data/protocol changes deliberately fail the audit. Preserve [v1's invalid numerical attempt](../native-syntax-v1-invalid/README.md), corrected [frozen v2 protocol](../../native-syntax-benchmark-v2.md) and [pre-run criticisms](../../reviews/native-v2.md). V2 is BF16 model/projection with FP64 normalization/storage; it is not an FP64 language model or a rescore of v1. No main-study histories, self-reports, probe or confirmation outputs were evaluated. The fresh [actual-artifact result critique](../../reviews/native-v2-result.md) independently reconstructed the complete failure and found no invalidating inconsistency; this is criticism, not approval.
