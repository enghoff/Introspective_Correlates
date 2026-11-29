# Published QA source audit: result

29 November 2026. The pinned public checkout lacks its default QA data file. Executing its actual accounting slice with all evaluated answers stipulated correct gives **144/288 = 50%** on the available mixed file, compared with **144/144 = 100%** among evaluated questions. The available all-ambiguous file gives **144/144 = 100%**. These are deterministic software fixtures, with no sampling uncertainty or chance baseline; no pretrained model was evaluated. This does not demonstrate an error in published numerical results.

The [prospective audit record](../../published-qa-source-audit-v1.md), authored `pilot/tests/audit_published_qa_source.py` and original immutable bytes define scope. Author commit `3ea8380a08e6ea601cf65f1b624f74ef29fc765b`; complete tree `ffc36411eccfd98f216791a2b8dfe08177a9c194`. External source/CSV files remain at `D:/ic-data/natural-case-source-v1`, outside git. Original Git blobs were verified before AST execution; the authored auditor checks SHA256 pins, not Git blobs. Independent review repeated both hash types.

Both actual CSV layouts passed the source loader's finite-stub call/count checks: mixed 144 source rows (72 True/72 False) become 288 loaded questions, 144 evaluated; contrastive 72 all-True rows become 144 loaded/evaluated questions. Deliberately two-token answers rejected every row. Actual source comparison accepted positive margin and rejected negative/exact tie, used final-position indexing, and failed on a stipulated wrapper exposing only lm_head. No real tokenizer, model/CUDA, nnsight alias, semantic answer, alternate intervention branch or published accuracy was tested. Non-answer stub token values are indistinguishable, so this is not exhaustive returned-tensor binding conformance.

Command, ordinary Python (not optimized), exit 0:

```powershell
& 'D:/ic-data/venv/Scripts/python.exe' pilot/tests/audit_published_qa_source.py --archive D:/ic-data/natural-case-source-v1 --output D:/ic-data/natural-case-source-v1/source-audit.json
```

The [fresh independent source critique](../../reviews/published-qa-source-v1.md) reran the auditor, matched the existing result and reconstructed denominators/Git blobs without project or author imports. No invalidating discrepancy for the narrow arithmetic/default-path claims was found. Trusted pinned AST execution is not a sandbox for arbitrary source; ordinary builtins are available and `assert` checks require non-optimized Python. The independent reviewer did not authenticate tree-to-commit association through network retrieval; investigator retrieval used pinned GitHub endpoints.

Retained small records: [original-source manifest](manifest.json), [CSV inventory](data-inventory.json), [complete source fixture output](source-audit.json). Original source and CSV SHA256/Git blob identities appear there. Auditor SHA256 `734fe93a53ae98cc2b44f1e116143db1476f669b78e449287b2a6dc2a14e79b6`; output SHA256 `298eebe7d10c2442205ce9417f30a877ad1832d385a215c0d50f12bf358539d4`.

Stop this bounded audit. Do not repair external source, substitute a CSV or call a future local adaptation an exact replication. The [decision/identity/access/resource ledger](../../published-qa-reproduction-case.md) records what remains unresolved. All closed local routes and main-study gates remain unchanged.

Subsequent documentary follow-up, without changing reviewed code/output: the [relevant proceedings pages and three public branches](../../published-qa-provenance-followup.md) were inspected. The methods/tables agree with preprint v1; all three branches share a data directory lacking the default. [Small follow-up manifest](provenance-followup.json). This does not authenticate an actual paper run or qualify any model.
