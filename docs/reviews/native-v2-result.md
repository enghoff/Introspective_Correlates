# Native v2: independent actual-artifact result criticism

29 November 2026. Fresh `/root/native64_result_review`, read-only, no inherited conversation. One bounded result checkpoint; no edits, inference, network, adaptive rescoring or confirmation access. Criticism is not approval.

Prompt supplied the frozen v2 protocol, actual runner/reducer/primitive, complete external raw artifact (manifest, summary, events, encoded inputs, all projection/probability files), independent launch/exit/console/audit companions, clean commit and original manifest digest. Asked the reviewer to reproduce the decision independently, decompose margin/mass and comma effects, assess numerical/replay controls and unsupported claims. Explicitly prohibited general syntax or introspection-null inference and post-hoc rescoring.

## Findings

The reviewer reproduced **2/8 qualifying sets versus >=6/8 required**, NPZ 2/4 and NPS 0/4 versus >=3/4 per category. Only technician and merchant qualified. The fixed decision is `stop_native_proxy`; advancing through its predictive-patching pass branch is not warranted. No invalidating numerical or artifact inconsistency was found in this scope.

| Clear prefixes | Signed margin passes | Unconditional mass passes | Both |
|---|---:|---:|---:|
| NPZ GP | 4/4 | 4/4 | 4/4 |
| NPZ no-comma non-GP | 2/4 | 4/4 | 2/4 |
| NPZ comma non-GP | 4/4 | 4/4 | 4/4 |
| NPS GP | 3/4 | 0/4 | 0/4 |
| NPS non-GP | 4/4 | 4/4 | 4/4 |
| Total | 17/20 | 16/20 | 14/20 |

Signed margin threshold is strictly beyond +/-0.35 nats in the expected direction; mass >=0.05 of the full distribution. These dependent criterion counts/set gates have unspecified chance, whereas a binary forced target guess has nominal 50% chance. Eight authored sets in two reused categories do not justify a population interval.

Artisan and gardener no-comma margins +3.375/+2.625 nats flipped to -2.375/-3.3125 with commas. All four NPS GP rows failed mass (0.000492114 to 0.0162682 versus 0.05 required); three nevertheless had expected signed margins. Historian also missed direction at -0.25 nats. Therefore do not call every failure a reversed preference. Retain the failed mass floor and all-variant rule.

Additional limitation: the gardener comma-prefix's highest-probability token decoded as `hog`, permitting the completion `hedge` + `hog`. Stable terminal-noun token boundaries do not ensure the word is treated as completed. Its fixed pair still qualifies at 0.088558 mass, underscoring that this gate does not establish a dominant or unique parse. No alternative token replacement follows.

All 32 FP64 probability vectors contained 151,936 coordinates and reconstructed exactly through the production BF16-to-FP64 normalizer. Independent Python stable summation found maximum normalization residual 4.365952044338428e-14 nats versus 1e-5 allowed. Independent raw normalization differed by at most 4.440892098500626e-14 nats. All four full probability/raw repeats were exactly equal (zero-nat difference versus <=0.002 allowed). Exit 0 and guarded elapsed 24.015 seconds were reproduced from retained records. The eager/sliding-window warning alone is not a demonstrated fault: retained config has `use_sliding_window=False`.

## Identity and reproduction

```text
commit 0ce09c897850c8fea82008fa53b2fd174f441f54
manifest a9cb65f8256707f6b462116e37dcf5a305ca4b983c55a8cc06799bc41f4461e3
protocol 06a64b962e291834fc1d8702a6e68fef8b3b5de555b90948dc5330dc414c48ff
dataset 7000c05b8b6f079118d7ca74eb22ccbbcc856afb2daa0664f864b97d644e3894
events 4419889f03cfe4fc9912da2f06ae4dd712c7be2352e183aa1a30b97f6c2e4647
encoded a4c4db57d433d4e6e3f844e5b754d829510c4cfafb9cc7bf6aebe547e5bafe42
summary 665acbbff6bb9d7c244baaeb4f48623168bc7a5e13d7134b64191ae414c768cb
runner 133f745270dd63e5703bad29214a19935cb38589a9a03003b4bd96c18f6d1bbb
reducer d08929004c8fc837bc8f8b080aafc82b2f56dc509b6df53c1a1eab15493327b9
native64 92fb9dcbca8631dfed757ed700c4599d78e64fa5ea410cdccdcc5388399337d1
console 6210e16911a7f3ec354e99e9931f6f22a951c5a77d97a55af82da9159016771b
exit 972ea30a207ec13e7313273edc89f8fa5dc2de5ec863eb8c6e2b2bcd6e704f18
audit 8d50a6138f8832dcd2c1b6ea8fbd5e2e42072d9027370856c7b947546c703d0b
```

Executed production audit with OMP/MKL/OPENBLAS thread variables all set to 4:

```powershell
D:/ic-data/venv/Scripts/python.exe pilot/syntax/run_native_v2.py --audit D:/ic-data/native-syntax-v2-qwen15 --manifest-sha256 a9cb65f8256707f6b462116e37dcf5a305ca4b983c55a8cc06799bc41f4461e3
```

It returned consistency true, 32 vectors checked, trusted-manifest comparison true and the failed gate. Independent arithmetic used a PowerShell Python here-string: load retained tensors, convert raw projections to double, compute `max(raw) + log(fsum(exp(x-max(raw))))`, subtract coordinatewise, reconstruct probabilities/margins/eligibility from recorded target IDs and compare full repeats. That arithmetic did not import the production reducer or normalization primitive.

## Investigator disposition

Preserve the complete result, all variants/alternatives and historical numerical failure. Stop this fixed proxy with no token hunt or predictive-patching pass branch. Treat lexical/punctuation/word-completion alternatives and low candidate mass as scope limits, not exclusions. No general syntax deficit or introspection null follows. Main semantic/history/report gates remain unmet; pursue independent method development after stepping back, without reopening closed instruments.
