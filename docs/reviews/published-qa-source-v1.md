# Published QA source audit: independent critique

29 November 2026. Fresh reviewer `/root/published_qa_source_review`, read-only working-tree checkpoint based on `982fe8f`; exact auditor/protocol hashes below identify the uncommitted reviewed additions. No files changed, network, downloads, model inference or external communication. Not approval or a natural-model gate.

## Exact prompt

```text
Fresh bounded read-only source/instrument critique under D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md. No edits, network, model inference, downloads, author module imports, access acceptance or external communication. Read AGENTS.md and docs/study-design.md as needed; exact working-tree code is pilot/tests/audit_published_qa_source.py and protocol docs/published-qa-source-audit-v1.md. Original immutable author sources/data/tree and result at D:/ic-data/natural-case-source-v1; author commit 3ea8380a08e6ea601cf65f1b624f74ef29fc765b, pinned SHA256 in auditor, source-audit.json captures investigator run. Critique whether auditor actually executes claimed hash-bound AST slices and supports narrowly stated conclusions: default dataset absent; mixed available CSV has 288 loaded/144 evaluated questions and stipulating all evaluated answers correct prints144/288=.5 vs144/144=1; all-ambiguous CSV144/144 gives1. Strict positive/negative/tie, last position, missing embed_out, multi-token rejection and stub tokenizer call contract checked. Nothing proves actual Gemma/nnsight aliases, tokenization, published numerical result error, or model semantics. You may run auditor read-only with output equal existing file or independently reconstruct arithmetic without project imports; do not execute external imports or unbounded source. Challenge missing controls, source/CSV identity, denominator scope, partial-execution fidelity, unsafe/unsupported conclusions. Return concrete prioritized findings, commands, exact artifact/source hashes, and limitations. This is one bounded checkpoint, not an approval or natural-model gate. Do not propose more toy elaboration. Files held stable during review.
```

## Reviewer response

The bounded audit reproduces the claimed source arithmetic. With every evaluated answer stipulated correct, the mixed CSV prints **144/288 = 0.50**, versus **144/144 = 1.00** among evaluated questions. The all-ambiguous CSV prints **144/144 = 1.00**. These deterministic fixtures have no sampling uncertainty or chance baseline. I found no invalidating discrepancy for these narrow conclusions.

Prioritized findings:

1. **Keep the reproduction claim narrow.** The pinned complete tree lacks the default `data_csv/garden_path_samelen_readingcomp.csv`. This establishes a missing default input in this snapshot. It does not establish that published numerical results are wrong, that other supplied data are intended substitutes, or that a fully specified historical baseline cannot exist elsewhere.

2. **The execution claim is accurate, with explicit stub boundaries.** The auditor compiles the original `load_examples` and `eval_example` definitions and executes original main-body nodes spanning lines 349–389. The selected final `for` node includes lines 384–389; the stated range is not truncated at line 384. No author imports execute. The no-intervention branch checks strict positive/negative/tie behavior and final-position indexing. `embed_out` absence fails on the stipulated wrapper; actual Gemma/nnsight aliases remain untested.

3. **Git-blob verification is outside the authored auditor.** The auditor checks SHA256 pins and tree metadata before compilation, but does not itself calculate Git blob IDs. Protocol line 7 should not be read as describing an additional auditor assertion. I independently calculated the three relevant source/CSV blob IDs and verified they match the supplied tree:
   - Source: `0a7ad37e8297730a20e812cee66d5c8c03f89131`
   - Mixed CSV: `0173d7ee29fa6a39bde39aaad16d487e1027f666`
   - All-ambiguous CSV: `237be851fcca1c1ac12799e57fb515e1b11b0f91`

   This closes the local content-to-tree comparison for this review. Without the commit object or independent retrieval, I did not authenticate the supplied tree's association with the author commit.

4. **Loader checks establish calls/counts more strongly than tensor-content binding.** All non-answer strings receive indistinguishable stub token values. The audit checks tokenization call text/order, ambiguity flags and correct-answer labels, but does not independently assert every returned sentence/question tensor binding or incorrect-answer field. This limits “paired No/Yes questions” to the inspected pinned implementation and checked call contract; it is not general loader conformance or semantic correctness.

5. **The AST runner is trusted-source execution, not a sandbox.** Whole definitions are compiled, and ordinary builtins remain available. Safety here rests on the exact pins and prior inspection of these finite source bodies. No claim of safe execution for arbitrary source should follow. The command uses ordinary Python; optimized execution would disable its many `assert` checks.

Verification command, exit 0:

```powershell
python pilot/tests/audit_published_qa_source.py --archive D:/ic-data/natural-case-source-v1 --output D:/ic-data/natural-case-source-v1/source-audit.json
```

Its existing-output equality check passed. Independently, I used a standard-library-only Python command to calculate SHA256/Git blob identities, parse both CSVs, reconstruct the denominators, enumerate selected AST node boundaries and check default-path absence. No project or author modules were imported.

Exact reviewed SHA256 values:

| Artifact | SHA256 |
|---|---|
| Auditor | `734fe93a53ae98cc2b44f1e116143db1476f669b78e449287b2a6dc2a14e79b6` |
| Protocol | `382743854441b951e568aa33c14663c48ca981276ed7e25f7ebbc26c4b1b9bd7` |
| `source-audit.json` | `298eebe7d10c2442205ce9417f30a877ad1832d385a215c0d50f12bf358539d4` |
| Author source | `2489ea179546b8751a34e707bfdc29efdce4ff882581a49f99e4783fee424857` |
| `tree.json` | `0ca21c46bf4c86179af11b69ed07b62b2fb09ec79e1f224a9d2f76a1ed204b90` |
| Mixed CSV | `74ffd0d537d3b84556fb45bec13a002ae904ca8ccdc20f6b3f38e4266f4bfd51` |
| All-ambiguous CSV | `43fd4230002b3f37aed043e93a333e0dcf1404ef75a3155b52881655d83556ae` |

This was one read-only checkpoint dated 29 November 2026. No files changed, network access, downloads, model inference or external communication occurred. It supplies criticism and independent reconstruction, not approval or a natural-model gate.

## Investigator disposition

Accept all five limitations. Preserve the exact reviewed code and prospective audit record. The source/result/decision records distinguish investigator archival Git-blob checks from the authored auditor's SHA256 checks, public pinned retrieval from the reviewer's offline reconstruction, and stub call/count behavior from returned-tensor or semantic conformance. No broad loader qualification or actual nnsight incompatibility is claimed. Run only ordinary Python on this inspected pinned source; do not expose this as a general source execution service.

No validity-critical disagreement remains for the narrow missing-default and denominator findings. The actual paper snapshot, model/tokenizer/wrapper behavior and scientific/resource case remain unresolved. Stop this bounded audit; do not add synthetic controls merely to turn it into natural-model qualification.
