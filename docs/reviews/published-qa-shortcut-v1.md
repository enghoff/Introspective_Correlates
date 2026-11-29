# Question-only shortcut: independent result critique

29 November 2026. Fresh `/root/published_qa_shortcut_review`, read-only at base `f6f2332ce3085baefe07fb85bebb7d17aea6c8d5` plus the hash-identified untracked audit/protocol. Actual CSVs, source, protocol, summary and all events inspected; no edits, network, model inference, acquisition or semantic-truth validation. No approval or natural-model gate.

## Exact prompt

```text
Fresh bounded read-only critique under D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md. No edits/network/model inference/acquisition/external communication. Read AGENTS.md and docs/study-design.md as needed. Inspect docs/published-qa-adaptation-v1.md and pilot/tests/audit_published_qa_shortcut.py (working-tree additions based on f6f2332), actual pinned CSVs at D:/ic-data/natural-case-source-v1, actual summary/events/source/protocol at D:/ic-data/published-qa-shortcut-v1. Request: independently reconstruct fixed question-only Did=>No, Was=>Yes, other=>abstain outcomes directly from hash-verified CSVs without importing project code; assess leakage/interface/denominators, discovery-selected/exposed-development limits, dependency, and what adaptation decision follows. Investigator output primary contrastive72rows:144/144 labels,72/72pairs,constant72/144; mixed144rows:144/288labels,0/144pairs,allDid; True subset72/144labels. No pretrained experiment/model mechanism, paper accuracy error or actual paper dataset identity is inferred. Supplies column labels, not independently verified semantic truths. Challenge any unsupported claim and concrete accounting/control gaps. Source SHA256 a1559a2466918ef0429635ca765107f876eec9cb2ff5e0643ee6a871b53f7771; protocol62cd89b027618d3b25783785b0ea9bb3d82fe61359e54662bf8679ac538ee99b; events fd33ce78368cef7802a3d867e781fcda89add04c1ef51a7f1da7215c81dbc9c1. No need to rerun production (would refuse existing directory). Return prioritized findings, hashes/commands and scope. Do not authorize new model/gate, search more shortcuts, propose answer-format tuning or assume independent approval. Files held stable until response. This is one bounded measurement checkpoint, not another toy suite.
```

## Reviewer response

The question-only rule reproduces **144/144 supplied labels (100%) and 72/72 both-correct pairs** on the primary contrastive CSV, versus **72/144 (50%)** for constant Yes. This supports rejecting unchanged raw-question accuracy as a standalone sentence-comprehension qualification gate. It establishes neither model shortcut use nor semantic truth, paper error, or the paper's actual dataset identity.

I found no invalidating discrepancy in that narrow result.

1. **Counts and retained events reconstruct exactly.** I independently parsed the hash-verified CSVs with `csv.DictReader`, used the named `Comp_Question_No` and `Comp_Question_Yes` columns, applied the declared first-word rule, and compared reconstructed records with all **432 retained events**, without importing project code.

   | Artifact/stratum | Correct/questions | Answered/questions | Correct/answered | Both-correct pairs | Constant Yes |
   |---|---:|---:|---:|---:|---:|
   | Primary, all/True | 144/144 | 144/144 | 144/144 | 72/72 | 72/144 |
   | Mixed, all | 144/288 | 288/288 | 144/288 | 0/144 | 144/288 |
   | Mixed, True | 72/144 | 144/144 | 72/144 | 0/72 | 72/144 |
   | Mixed, False | 72/144 | 144/144 | 72/144 | 0/72 | 72/144 |

   Each primary construction has **48/48 correct questions and 24/24 both-correct pairs**. Each mixed construction has **48/96 correct questions and 0/48 both-correct pairs**; each flag-by-construction cell has **24/48 correct questions and 0/24 pairs**. Primary first words are 72 `did` and 72 `was`; all 288 mixed questions begin `did`. There are no actual abstentions. Nominal binary guessing is 50%; an independent-pair chance calculation is not warranted. These are exhaustive artifact counts, with no sampling uncertainty for the counted files and no demonstrated population generalization.

2. **The operational shortcut interface is clean, but the finding is discovery-selected.** `predict` receives only the question string. Source inspection shows no access to sentence, flag, condition, row number, column identity or supplied label inside that function. Evaluation labels are assigned separately. Nevertheless, visible examples motivated selection of this particular rule and primary artifact. The documentation correctly disclaims blind discovery and confirmation. Hashes establish inspected bytes, not independent evidence that the rule/protocol preceded enumeration.

3. **There is a small accounting gap against the protocol's reporting promise.** The protocol asks for results by dataset/flag/construction, while `summary.json` contains all rows, True rows, and construction marginals, but omits the False stratum and crossed flag/construction cells. My reconstruction above supplies those omitted counts. This does not alter the conclusion, but the final record should show them or explicitly narrow the reporting promise. The all-row mixed denominator must remain 288 questions; the source-loader True subset is a separate 144-question diagnostic. Real tokenizer eligibility remains unmeasured.

4. **Guard implementations and exercised corruption controls must be distinguished.** The script includes input-hash, flag, width and construction guards, but the four reviewed artifacts do not demonstrate rejection runs for deliberately wrong fingerprints or malformed metadata. Its embedded controls exercise literal Did/Was/unsupported/empty questions and accounting identities. Also, header validation checks only width; it does not validate exact header names or their order. Exact pinned CSV hashes plus my named-column reconstruction resolve that risk for these actual files. They do not establish a reusable malformed-schema qualification. The complement identity is chiefly bookkeeping, not an independent scoring control. The inverted rule scores **0/144 primary labels**, but **144/288 mixed labels**; calling it uniformly “deliberately wrong” would overstate its role.

5. **Dependency is substantial and correctly prevents inferential expansion.** These are paired questions and reused construction material, not 432 independent semantic trials or two independent replications. The primary contains 72 unique question pairs but only 140 distinct question strings. The mixed file contains 75 unique question pairs across 144 rows: 69 pairs occur twice and six occur once. The files share 42 distinct No-question strings. These observations establish reuse, not a complete ambiguity-family partition. No family-level uncertainty or fresh-material claim follows.

6. **The adaptation decision is narrower than a general rejection of QA.** The unchanged primary artifact cannot make high supplied-label accuracy diagnostic of sentence-dependent comprehension: a sentence-blind rule already attains its ceiling. The mixed artifact's 50% rule result does not validate that alternative. This checkpoint supports closing the proposed unchanged standalone qualification use and recording why it supplies no sufficient acquisition benefit. It does not authorize a replacement task, model acquisition, production adapter, reopened response-format route or main-study gate. A descriptive conceptual replication remains a distinct, currently unestablished decision case.

Verified SHA256 values:

```text
Primary CSV  43fd4230002b3f37aed043e93a333e0dcf1404ef75a3155b52881655d83556ae
Mixed CSV    74ffd0d537d3b84556fb45bec13a002ae904ca8ccdc20f6b3f38e4266f4bfd51
source.py    a1559a2466918ef0429635ca765107f876eec9cb2ff5e0643ee6a871b53f7771
protocol.md  62cd89b027618d3b25783785b0ea9bb3d82fe61359e54662bf8679ac538ee99b
events.jsonl fd33ce78368cef7802a3d867e781fcda89add04c1ef51a7f1da7215c81dbc9c1
summary.json 3a8a3b08c840872181cecb5575670c74a68e02dfe158461483ac49c7bc607976
```

Archived source/protocol bytes equal the working-tree files. HEAD is `f6f2332ce3085baefe07fb85bebb7d17aea6c8d5`; both additions are untracked, consistent with the recorded dirty state.

Reconstruction command used PowerShell's here-string pipeline into `D:/ic-data/venv/Scripts/python.exe -`, with standard-library `csv`, `hashlib`, `json`, `pathlib` and `collections`. For each named question column, it computed `{'did':'No','was':'Yes'}.get(question.split()[0].lower())`, reconstructed all event fields, asserted exact event-list equality, and asserted equality of every existing summary group. A second standard-library pass counted question-pair reuse. I did not rerun the production audit.

Scope: fresh bounded read-only review under `introspection-review`; actual source, protocol, CSVs, summary and events inspected. No edits, network, model inference, acquisition, independent semantic-truth validation or experiment approval.

## Investigator answers

Accept the narrow conclusion and all limitations. Preserve measured code/protocol/summary unchanged. Added a separately named [strata reconstruction](../results/published-qa-shortcut-v1/strata-reconstruction.json), using named columns without project imports, which exactly reconstructs all 432 events and supplies every flag-by-construction cell and question-pair multiplicity. The table above also supplies the omitted False aggregate. No earlier denominator or score is overwritten.

Do not call the file guards a demonstrated general corruption suite, the inverted rule uniformly wrong, the data semantically validated, or the fixed artifacts independent trials. The result is discovery-selected development evidence. Stop the fixed audit and close unchanged standalone qualification on the primary artifact. The mixed artifact's null for this one rule does not qualify it or authorize another prompt/model search. No validity-critical disagreement remains for this bounded conclusion.
