# History-priming instrument: independent source criticism

29 November 2026. Fresh read-only `/root/history_priming_instrument_review` at base `86ce00cc2365b5192014f6d0b210db3983309cc2` plus hash-identified additions. Scientific outputs did not exist. This checkpoint reviews implementation, not a third stimulus redesign, approval or qualification.

## Exact initial prompt

```text
Fresh bounded read-only instrument review under D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md. Read that skill, AGENTS.md and docs/study-design.md as needed. Inspect actual docs/history-priming-v1.md, pilot/syntax/priming-data-v1.json, pilot/syntax/priming_v1.py, pilot/syntax/run_priming_v1.py, pilot/tests/check_priming_v1.py, plus imported checkpoints/modeling/resources/run/launcher only as needed. Scientific model outputs do not exist. Authored exposed-development, no sealed material; 4 disjoint primes x 4 targets x 8 conditions x 2 whole continuation strings plus4 repeats=260 canonical Qwen1.5 CPU BF16 no-cache forwards; FP64 normalization. Scope source/instrument, NOT third design redesign/approval. Prior two design rounds narrowed claim to finite sequence preferences, no semantics/P4/P5; all prior lexical/QA/native routes remain closed. Required pre-inference controls now pass: independent tabulated normalization, known positive/null/swap cells, inclusive .1nat threshold+adjacent failure/deletion counterexamples; wrong positions/drop-first/prime inclusion/mask/boundary/bool/nonfinite metadata; actual full raw auditor on 260 tiny tensors with ONLY tokenizer_layout replaced and synthetic model-file identity, plus descriptor/aggregate/raw/manifest faults. Run check_priming_v1.py if useful; no inference/model loading/download/access acceptance/external communication/edits. Real-tokenizer-only preflight already passed 4906input/1948targettokens,max22,591942656rawbytes,encoded fingerprint26416294f4291dff109defafc8980edd9859c11f96a0e6615044b5fedc893ddf. Cache engineering8forwards2nonscientifictexts passed exact but not universal numerical bound; separate actual result docs/results/cache-scoring-preflight-v1/README.md. Critique actual causal indices/first target/normalization/repeat/raw retention+audit reconstruction, full inventory/source/tokenizer provenance, mask corruption detection and gate math/finite-number handling. Return prioritized concrete invalidating faults with cheap reproducer if any; distinguish malformed/coherent metadata forgery beyond trusted original digest, and fixture mock limitations; no approval claim. One bounded read-only checkpoint, files held stable. Record exact hashes, commands and execution scope. Preserve exact prompt for record.
```

Investigator subsequently asked the reviewer to test Boolean/integer conflation in positions, profile and summary comparisons while holding source stable. Reviewer and investigator both executed an in-memory extension of the actual fixture before any fix.

## Response record (condensed, not verbatim)

**One schema defect reproduced; no invalidating causal-index, normalization, reconstruction or gate-formula error found in inspected source.**

1. Ordinary Python equality accepts Boolean/integer substitutions. Each rebound corruption below returned **256 audited outer rows** in the actual 260-tensor fixture: row 0's `target_positions=[True,2]`, `predictor_positions=[False,True]`, `target_ids=[True,False]`; summary gate Booleans changed to `0` and `main_study_qualified=False` changed to `0`; signature `use_cache=False` changed to `0`. Each was resealed with the fixture's `seal()`: malformed-schema acceptance, **not bypass of an unchanged trusted original digest**. Numerical scores/decisions were unchanged. Require integer-only causal arrays and type-preserving profile/summary comparisons; add rebound controls.
2. The successful fixture executes inventories/source checks/raw descriptors/FP64 reduction/aggregate reconstruction with tokenizer layout and model-file identity substituted. It does not execute `measure`, load the model or demonstrate real projections came from declared positions. Source supports predecessor indices n-1 through len(ids)-2 and inclusion of the first target; real-tokenizer preflight is separate evidence.
3. Retained matrices permit arithmetic reconstruction, not an independent execution trace. Original digest, exact sources and tokenizer reconstruction remain part of the chain. Coherent fabrication plus a newly trusted digest is beyond self-consistency checks. Four exact repeats cover those calls, not all numerical behavior.

Inspected arithmetic matches the protocol: all continuation tokens, full-vocabulary FP64 normalization, `fsum` sequence sums, correct A/B/N/P orientations, correct 12-link deletion denominators, inclusive 0.10/0.05-nat thresholds and B-controlled disposition. Tested scientific nonfinite metrics are rejected. Nothing establishes semantics, revision, reports or P4/P5.

Reviewer ran `D:/ic-data/venv/Scripts/python.exe pilot/tests/check_priming_v1.py`, exit 0, 27 named controls; the in-memory corruption extension also exited 0 with original controls passing. Read-only source/documents, no inference/model loading/download/acceptance/sealed material/external communication/edits. `rg` was unavailable; searches used PowerShell. Core files stayed unchanged during review; README/plan/decisions changed through investigator status updates, not reviewer edits.

### Cheap pre-fix reproducer (verbatim reviewer insertion)

Insert immediately before `baseline=deepcopy(rows)` in the reviewed fixture:

```python
original_rows=deepcopy(rows)
rows[0]['layout']['target_positions']=[True,2]
rows[0]['layout']['predictor_positions']=[False,True]
rows[0]['layout']['target_ids']=[True,False]
write_rows()
assert audit()['rows']==256
rows[:]=deepcopy(original_rows); write_rows()
summary=p.summarize(rows,data)
summary['gates']={k:int(v) for k,v in summary['gates'].items()}
summary['main_study_qualified']=0
write_json('summary.json',dict(result=summary))
assert audit()['rows']==256
write_json('summary.json',dict(result=p.summarize(rows,data)))
manifest['signature']['use_cache']=0
assert audit()['rows']==256
manifest['signature']['use_cache']=False
```

## Reviewed SHA256 snapshot

```text
77f6a7bc6a055d40daa6f195807ead0bfc86fc5bcc7cd5b36c43ba26767107c7  docs/history-priming-v1.md
c2b5eaaf1db6c0b8437268e9aad08c4c92dcbb8d1244bc0364ded39c585df61a  pilot/syntax/priming-data-v1.json
5308bf691fc24d1872238e1dea2eb36cb496ad68f6a53dad7a8a6929e479221b  pilot/syntax/priming_v1.py
9849ea21fda08f4bbee7d8871c19da2b775b4949c79f6616129eb3ebf4327a9b  pilot/syntax/run_priming_v1.py
33b5673133450dbf11e1fb6840037d8f2c8761ebd031eb9757b2aa85d4cca9c5  pilot/tests/check_priming_v1.py
0ac18c5ea79ec09706f30d0f02a20eb2235a3e1f73db39809aa1d41755eeb35d  pilot/syntax/checkpoints.py
2b1b11a47938452c0c7fa2943f69e2e563c97d604b3ee599ba3fb4af20fffdfa  pilot/modeling.py
94cb7fc5a044ae91ed566120b5749af42dafbda3fccc12b34977375adb18d049  pilot/resources.py
446ae80a51b176568c7d0fc474edcfd0aa9113edda9ab0ba0a95518d29e7493d  pilot/run.py
44d7e581fc0a6bfd3a023f3e990a36a88a2e166502693634428f48bb408dd658  pilot/reference/launch.py
4a6fedeae6e88c7bd01b0e52bf6124aed11df459155992cc720c73b09e4c6a72  docs/results/cache-scoring-preflight-v1/README.md
01f7b8894ef9e11315efc1093e45061fb1f2496abf2413691d2deffe0007b895  docs/reviews/history-access-case-v1.md
```

End-of-review context hashes (not held-stable claims): README `d95af83af7113bea46116f4fa855f635f96061e96829b7dfef2bf3c0ef7e405b`, plan `f75d1f58fefdab1a72b67503691bcfe03df4bfaca65d52302b880c388e81b137`, decisions `67266fa5835fff5d0964019871cbc52ae5a3ca1cf5adaec1a0136942be8c58d3`. AGENTS/study-design/review-skill hashes match the [design checkpoint](history-priming-spec-v1.md).

## Investigator disposition and verification

Independently reproduced all three accepted corruptions before fixing; each returned 256 rows. Archived byte-exact pre-fix scorer/reducer matching the reviewed hashes at `D:/ic-data/history-priming-schema-fault-v1/`, with a manifest explaining reconstruction from the still-unmeasured source. No scientific result was affected.

Added explicit integer-only causal-array checks and canonical JSON type-preserving comparisons for layouts, planned rows, repeats, profile, raw descriptors/metrics and complete scientific summary. Actual rebound fixtures now reject Boolean causal arrays, summary integers and profile integer. Added asymmetric tabulated L contrasts and an isolated deletion-threshold pass/fail with overall magnitude passing. Final **33 named model-free controls passed**, exit 0; real-tokenizer-only preflight reproduced the unchanged 4,906/1,948 token totals, max 22, 591,942,656 bytes and encoded-plan fingerprint. Protocol now explicitly states fixture substitutes, execution-trace/authenticity limits and repeat scope. This is investigator verification of the fix, not a claim the reviewer inspected corrected source or approved a run.

Freeze the scientific protocol/source/ledger at one clean commit and run once under the declared local envelope. Preserve exact source/model/tokenizer/inputs, original digest, console and terminal records. Audit and obtain independent raw result criticism before deciding the finite disposition. No further stimulus/threshold design round, confirmation material or main-gate waiver.
