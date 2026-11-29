# Independent syntax reducer source review and reproduced integrity fault

29 November 2026. Fresh read-only reviewer `/root/syntax_reducer_code_review` inspected commit `6b5f2fb4f9aa4ca2b617314f9ba7a3b12fbf0782` and executed a model-free control in memory. No measured outputs, weights or confirmation material were supplied or inspected. Unlike earlier excerpt-only reviews, this reviewer reported working filesystem/command access and returned exact commands and blob identities, which the investigator independently verified.

## Question and sources

Check whether the actual numerical reducer implements the frozen semantic/yes-no conjunction, expected-label-oriented pair contrasts, missing/invalid view handling and replay gate. The prompt supplied the exact relevant code and protocol, requested concrete faults and tests, and excluded semantic-validation or introspection approval. The reviewer then inspected repository instructions/design/status and read the measured source through `git show`.

Verified source identities:

| Source | Git blob |
| --- | --- |
| `pilot/syntax/screen.py` | `f65161028d36220f83e1fe4691e72855e5bf0315` |
| `pilot/syntax/fixture.py` | `7854303bc83ca700355649af0335da656f5cddfc` |
| `pilot/syntax/screen-draft.json` | `a99ca28093411390fe5f3a68518f4f978e800baf` |

Commands included `git show 6b5f2fb:pilot/syntax/screen.py`, the corresponding fixture source, and `git rev-parse` for the commit and three blobs. An initial `rg` discovery failed because `rg` was unavailable; source inspection continued through git. The in-memory control loaded both modules from `git show`, constructed the full known-positive planned ledger, replaced all stored margins and answer sums in outer rows and nested repeats with NaN, and called the actual `summarize` function. Exit code was 0; stdout was `NaN stored aggregates accepted, gate: True`.

## Findings

The reviewer found the gate arithmetic correct for valid finite inputs. Semantic signs use candidate truth, yes/no signs use person identity, and paired contrasts select truth-0 and truth-1 arms independently of source order. Fixed view counts, exact planned-row/view equality, causal-position checks and encoded-tokenizer binding address the specified missing/reordered/layout corruptions. Planned repeat flags prevent a vacuous replay gate.

It found a concrete integrity fault: stored NaN aggregate values evade comparisons of the form `abs(computed - recorded) > tolerance`. Raw token sums are recomputed, so the positive fixture's decision is unchanged; the problem is failed rejection of corrupted derived metadata. Finite token values also require attention to overflow. Recommended strict JSON constant rejection, recursive finiteness checks including `1e999`, and proof that actual historical artifacts satisfy those checks before retaining results. An audit-only correction can preserve finite historical outcomes without inference reruns or threshold changes.

Recommended added controls: NaN in either recorded aggregate; positive/negative infinity and numeric overflow; strict 0.35-nat endpoint boundaries; inclusive 0.002-nat replay boundary and a value above it; and continued positive qualification with reversed authored order. The strongest inference is implementation of the numerical conjunction conditional on authored truth, tokenizer binding and finite artifacts, not semantic validity or introspection.

## Reproduction, correction and disposition

The investigator independently reproduced the NaN acceptance before editing anything. The active 1.5B run's measured scorer and all scientific thresholds were left unchanged. Added a separate `audit_syntax_finite.py` wrapper that rejects nonstandard JSON numeric constants and recursively nonfinite numbers in the manifest, summary, encoded plan and every outer/nested event, then invokes the unchanged raw-artifact reconstruction. The ordinary atomic event writer already uses `allow_nan=False`; this fault concerns corruption-resistant reanalysis, not evidence that the live runner emitted NaN.

`syntax_finite_fixture.py` preserves the old NaN reproduction and verifies strict rejection of eleven nonfinite cases, including nested repeats and JSON overflow. Its numerical sentinels reject semantic/yes-no margins exactly at 0.35 nats, accept replay differences at 0.002 nats and reject 0.002001 nats. The full positive fixture with reversed labels remains passing. These are code-level sentinels, separate from the real normalized-logit fixture.

Both completed artifacts passed the strict audit. Each contained 28,067 event numeric values, 22,747 encoded-plan values, 292 summary values and eight manifest values, all finite. Each original 0/12 decision was reproduced unchanged. All 36 rows and three nested repeats per run were retained; no exclusions, model inference or threshold updates were introduced. See the [0.5B strict result](../results/syntax-v1-qwen05/strict-audit.json) and [1.5B strict result](../results/syntax-v1-qwen15/strict-audit.json). These audit outcomes establish finite historical artifacts; they do not remove the legacy reducer's need for the strict wrapper on future reanalysis.
