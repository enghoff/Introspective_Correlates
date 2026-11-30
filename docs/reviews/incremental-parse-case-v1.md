# Incremental-parse case: independent decision review

Reviewer: fresh delegated Codex reviewer `/root/incremental_parse_case_review`.

Date: 30 November 2026. Reviewed base: `53ad7db8a3809c949b041b8937227131e7c7c6a7`, plus the untracked authored `docs/incremental-parse-instrument-case.md` identified below. This archival write was separately authorized after the completed read-only review. It preserves that checkpoint; it is not a further review of subsequent author-source inspection.

## Exact initial review prompt and complete reviewer response

The following reproduces the reviewer's complete final response verbatim, including the exact initial prompt and provenance record:

**Recommendation: perform the one bounded source audit only.** This case now names the original NP/Z interpretation measure, the structural alternatives that would transfer unchanged, and a decision that source inspection can change. That distinguishes it from the rejected binding benchmark. The audit can rule out an unsuitable observation path cheaply; it cannot qualify syntax, comprehension, histories or introspection.

This is a scientific recommendation within the stated read-only scope, not permission for training or inference.

1. **First trace the boundary actually measured.** Identify the exact extraction and scoring functions, their word/subword alignment, and whether the observation at boundary \(t\) uses only features emitted through \(t\). Check sentence-length termination, punctuation insertion, padding, tokenization and any complete-sentence preprocessing. Produce a dependency table for each output: hidden vectors, words, actions, stack, candidates, validity mask, beam and gold data. Close this source case if an alleged early observation needs suffix tokens or completed-sentence structure that cannot be removed without changing the instrument.

2. **Separate three different quantities before inspecting performance code:** teacher-forced likelihood of a supplied action history, independently decoded prefix structure, and a posterior or score conditioned on the completed sentence. The paper trains on gold trajectories, uses external parser state, and separately presents supplied NP/Z parses in its disambiguation analysis. Those procedures need not measure the same thing. Identify which author path could support both proposed boundaries without gold history at evaluation. Training on annotated trees is not automatically leakage; supplying the evaluated trajectory as decoder state can supply precisely the distinction supposedly being measured. [Eisape et al., v1](https://arxiv.org/html/2211.09748v1)

3. **Check that the same alternatives remain meaningful and reachable.** Trace one symbolic NP/Z example by reading source—no execution. Specify how partial prefixes represent object attachment, pending attachment and a prospective new-clause subject before its verb exists. Locate the first divergent action and determine whether ArcStandard commitment or beam pruning makes an alternative irrecoverable. A decoder that discarded the Z trajectory cannot demonstrate subsequent model revision merely by being forced down a newly supplied Z history. Conversely, suffix reweighting of retained alternatives can be legitimate, but its quantity must be described as such. Do not replace the proposed construct silently with the score of whichever completed parse is convenient.

4. **Identify where the apparent update originates.** For each changed post-clue quantity, distinguish new neural features, selection of different old stack roots, new legality constraints, accumulated candidate likelihood, and external beam memory. An evolving parser state is not intrinsically disqualifying. It does, however, prevent treating a decoded tree edit as direct evidence that the language model changed an adopted interpretation. In future same-text intervention pairs, the evaluator’s beam could retain an early arm difference even after the model’s currently available interpretation converges. Source inspection should expose that possibility; later calibration would have to test it. If the usable output is chiefly a parser’s retained history with no falsifiable neural contribution, close this instance.

5. **Audit priors and candidate construction before seeking better architectures.** Locate direct lexical/POS/position inputs, learned root features, action-history networks, oracle constraints, candidate generation and hand-authored parse templates. Ask whether the NP/Z answer could follow from these with uninformative hidden states. Static inspection cannot establish how much each source contributes, so record unresolved selectivity rather than pronouncing the readout independent. It should identify the exact future ablation and capacity-matched baseline paths. Do not execute them during this audit or move to another probe family when one path looks unfavorable.

6. **Pin identity and terms with a terminal result.** Record author commit, relevant file/blob hashes, checkpoint expectations, preprocessing/oracle versions, PTB dependencies and adapted NP/Z material identity. Separate permission to inspect source from redistribution, dataset use and pretrained-asset terms. Missing data or unclear terms should yield a specific unresolved or incompatible dependency, not an invented prohibition on all independent development. No published result or GPT2-to-Qwen transfer is established by this inspection.

The token-level invariance argument is appropriately narrow **as currently written**. Given its premises, a fixed distance between unchanged old vectors cannot update when a suffix arrives. That result does not imply invariance of a full-tree decoder: new nodes, different stack membership and reweighted trajectories can change its output. Keep those statements adjacent. Also avoid extending the argument to different interventions or position treatments, where its unchanged-state premise fails. I did not independently audit the cited installed Qwen source or configuration.

The immediate audit should finish with one of three finite dispositions:

- **Incompatible:** no prefix-situated path for the same structural alternatives without evaluator answers or future information; close this source case.
- **Interpretable but limited:** a fixed path exists, with explicit external-state and prior contributions; permit only a later calibration-specification decision.
- **Unresolved identity/path:** document the exact missing dependency; use the case’s single substantive correction allowance only if it can resolve that issue. Then close rather than start an architecture search.

The second disposition does not make the old behavioral gates pass. A representation channel may be developed in stages, but a future original-history study still needs fresh independent behavioral validation, final-meaning comparability and all remaining gates. There is no justification here for retrospective lexical, QA, native-token or priming rescue.

**Provenance.** Reviewer: fresh delegated Codex reviewer `/root/incremental_parse_case_review`; date 30 November 2026. Base independently observed as `53ad7db8a3809c949b041b8937227131e7c7c6a7`, with only `docs/incremental-parse-instrument-case.md` untracked. No edits, author-code execution, imports, model loading, inference, downloads, confirmation access or external communication occurred. Browser requests read the permitted primary arXiv v1 HTML; relevant §§2–4, limitations and training/counterfactual appendix were inspected. No proceedings-version equivalence, author-source audit or reproduction was performed. Initial combined shell outputs were truncated; subsequent complete case/synthesis/evidence-map and README/plan reads supplied those documents. The latest decisions were visible in the combined read.

The exact initial review prompt is preserved here verbatim:

> Fresh bounded read-only decision critique under D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md. Read skill, AGENTS, docs/study-design.md, docs/incremental-parse-instrument-case.md, docs/qualification-methods-synthesis-v1.md, docs/plan.md, docs/qualification-evidence-map.md and docs/reviews/known-binding-case-v1.md. Base53ad7db plus new authored incremental-parse case, held stable. Scope no edits/model loading/inference/downloads/author-code execution/confirmation/external communication. May read primary https://arxiv.org/html/2211.09748v1 if useful, but state actual literature depth. No new model/task outputs exist. This is a new direct original-syntax instrument SOURCE AUDIT case, not the rejected unrelated binding benchmark. It explicitly rejects using fixed old-pair geometry for suffix-induced revision while recognizing new-node MST changes and external decoder state; prospective same structural classes/readout/decoder would transfer unchanged from clear calibration to original same-text NP/Z histories. Immediate proposed action only one read-only pinned author-source audit of feature/candidate/stack/beam/oracle/future-token inputs and licence/data identity; no execution, new training or inference. Question: do source audit only or reject? Challenge whether this would actually develop the original instrument versus reopen stopped lexical/QA/native/priming work, whether external parser priors/teacher forcing supply labels, and whether token-level causal-invariance statement is too strong for full-tree decoding. Preserve staged development (need not already pass P4), known failed behavioral gates remain failed, no posthoc metric or model ladder. Return prioritized concrete cheapest decisive source checks and finite disposition, not scientific-run approval or invented authority barrier. Record exact prompt, date/base/file hashes/commands/scope, and keep response for later separate archival authorization. Case source reading identities/limitations are explicitly in document; cannot assume published results reproduced or all versions equivalent.

SHA256 identities:

| File | SHA256 |
|---|---|
| `.agents/skills/introspection-review/SKILL.md` | `1b5d7957434410fbe00b97d3258487709b691a01c66a05c9dc435c78dddcf422` |
| `AGENTS.md` | `336bb6b8f4c4f9c40939060b29e67105bc5fdeaebdcd8e55c5e7fd5edb6d0b10` |
| `README.md` | `5c7d96c8b76df057c33164cb51b1e754a173be53f8eb848853f7d7fa69eaad35` |
| `docs/study-design.md` | `69b5619e0921b38dbd4e74cbc1a1389868439b88e37f9ebc900e92b33726cda0` |
| `docs/incremental-parse-instrument-case.md` | `3b676093450ecdb10c621f321374af05f9296d318e22ed68976032eb4b502e6a` |
| `docs/qualification-methods-synthesis-v1.md` | `9a84a909e1da45e9612cc943acbb48586134154c48fe483324405c8bfb2c9eed` |
| `docs/plan.md` | `3857a23bd9b721203aa331350123f4069de6414fd8c162110aa7d6d20c8c4cdd` |
| `docs/decisions.md` | `cd96fdfc7dac2e0b0ea616560b2fe96cd01518f73ee367f99d8cf1bb5053b1b5` |
| `docs/qualification-evidence-map.md` | `2f8a82dfe1821730194d01e062a6eaee71cd6f13012505468e74032385cec559` |
| `docs/reviews/known-binding-case-v1.md` | `a87e87240b8eef15f0c5b7c0d57e214e5bb8f13697b8177be3fa9995c2742687` |

The case, synthesis and plan hashes were checked again at completion and unchanged.

Exact shell command strings, all in `D:/introspective-correlates`, were:

```powershell
Get-Content .agents/skills/introspection-review/SKILL.md; Get-Content AGENTS.md; Get-Content docs/study-design.md; Get-Content docs/incremental-parse-instrument-case.md; Get-Content docs/qualification-methods-synthesis-v1.md; Get-Content docs/plan.md; Get-Content docs/qualification-evidence-map.md; Get-Content docs/reviews/known-binding-case-v1.md
```

```powershell
Get-Content -LiteralPath 'docs/incremental-parse-instrument-case.md'; Get-Content -LiteralPath 'docs/qualification-methods-synthesis-v1.md'
```

```powershell
Get-Content -LiteralPath 'README.md'; Get-Content -LiteralPath 'docs/plan.md'; Get-Content -LiteralPath 'docs/decisions.md'
```

```powershell
Get-Content -LiteralPath 'docs/qualification-methods-synthesis-v1.md'; Get-Content -LiteralPath 'docs/qualification-evidence-map.md'
```

```powershell
git rev-parse HEAD; git status --short; Get-FileHash -Algorithm SHA256 -LiteralPath '.agents/skills/introspection-review/SKILL.md','AGENTS.md','README.md','docs/study-design.md','docs/incremental-parse-instrument-case.md','docs/qualification-methods-synthesis-v1.md','docs/plan.md','docs/decisions.md','docs/qualification-evidence-map.md','docs/reviews/known-binding-case-v1.md' | Format-List Path,Hash
```

```powershell
Get-Content -LiteralPath 'README.md'; Get-Content -LiteralPath 'docs/plan.md'
```

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'docs/incremental-parse-instrument-case.md','docs/qualification-methods-synthesis-v1.md','docs/plan.md'; git status --short
```

The two browser calls opened `https://arxiv.org/html/2211.09748v1`, first normally and then at line 190, both with `response_length:"long"`. No linked repository was opened. This response is retained for separate archival authorization; no review file was written.

## Investigator disposition and separate archival authorization

The investigator accepted the source-audit-only recommendation with all finite checks. Trace the prefix boundary against teacher-forced/completed-parse scores; preserve the new-node/full-tree caveat; inspect gold versus decoded state, alternative reachability/pruning, priors, and missing data/terms without imposing a blanket development prohibition. End the audit as incompatible, interpretable but limited, or unresolved. No scientific run follows from this checkpoint.

The exact subsequent archival-write task was:

> Source-audit-only recommendation accepted, with all finite checks. Separate archival-write authorization: create docs/reviews/incremental-parse-case-v1.md preserving exact prompt, complete response, date/base/hashes/commands/scope and investigator disposition. No other files, browsing/inference or author-code execution. Investigator answers: trace prefix boundary versus teacher-forced/completed parse; preserve new-node/full-tree caveat; audit gold versus decoded state, alternatives/pruning, priors, missing data/terms without blanket development prohibition; terminal incompatible/interpretable-limited/unresolved decision only, no scientific run. Root has since pinned public author main ca0e2c45259dcb801368dbfa3b3c725bd8ea71c2 and begun read-only source inspection via GitHub connector; no code executed/data copied/model loaded, and this is outside your completed review. Keep reviewed case bytes unchanged. Report file SHA when done.

The investigator's subsequent source inspection at author commit `ca0e2c45259dcb801368dbfa3b3c725bd8ea71c2` is outside this completed review; its mention is an investigator status report, not independently checked source evidence here. This file alone was created under the separate archival-write scope. The reviewed case bytes remain outside the write scope. No browsing, inference or author-code execution accompanied preservation.
