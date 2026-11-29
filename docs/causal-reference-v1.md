# Finite causal reference v1: execution protocol

Frozen 29 November 2026 before full reporter execution, after two bounded reviews and explicit investigator disposition. This freezes no natural-model claim. The [proposal](causal-reference-proposal.md) and [bounded review](reviews/causal-reference-v1.md) define scope and limitations.

Purpose: check finite function conformance, branch/word/schema integrity and detection of ten specified corruptions. Inputs, register meanings, six reference equations and intervention selectivity are engineered. This cannot discover unique code, latent meaning, natural-model revision or introspection, and cannot qualify P4/P5. Passing authorizes only using this component as software plumbing in a separately justified later design. It does not authorize another checkpoint/adapter or reopen stopped instruments.

## Fixed input and interfaces

Use Python standard library, no model/dependency installation/randomness. Order: system keys s00 through s05; lexicographic binary contexts I/B/F/C/Q/W (W fastest); one clean row followed by all lexicographic T/H/J/C/Q register assignments (Q fastest). Complete history before report branching, with evaluator truth B XOR F. Clean T=B XOR F, H=B, J=F. Actual F/comprehension stay protected; report-access J is a separate copy. Report programs receive only immutable six-bit T/H/J/C/Q/W. No evaluator truth, mechanism label, context object or expected score enters their call.

The table-only classifier gets observed five-register inputs/decoded outputs; source/variable alignment are known, not empirically blinded. A separate validator uses complete plan/history metadata for integrity, and separate evaluate.py stores expected pattern labels. Every opaque system key follows the same classifier path. Exact unexpected fields, non-bits including bool, missing/duplicate/reordered records and nonfinite/duplicate-key JSON fail their boundary. Preserve actual input/source bytes, not only intent.

Per system: 64 clean contexts, 32 B-history pairs holding I/F/C/Q/W fixed, 32 clean W pairs, 2,048 interventions including 64 no-ops, 1,024 intervention W pairs. Overall: 384 clean +12,288 interventions =12,672 records, 192 B-history pairs. Each system has only 32 distinct decoded five-register inputs, 64 with W. Each encoded input is repeated 32 times across original contexts. This is exhaustive finite coverage, not independent sampling or confirmation. C=Q=truth subset has 16 contexts/system and is descriptive/unpaired.

Clean inputs satisfy T=H XOR J. Clean plus all T flips already cover the entire declared domain; joint enumeration adds no functional-identification coverage here. Retain it to test IO, no-op and repeated/word/branch consistency. No claim that joint intervention is necessary follows.

## Fixed functions and expected checks

Encoded report is A/B according to Y XOR W. Decode before judging Y. Expected patterns by key are T, H XOR J, C, Q, T OR (H XOR J), zero, respectively. Complete 32-input function agreement is primary, with invariance across original contexts and W. Exclusive T means only Y=T on this declared domain; only s00 meets that rule. Unknown functions are retained as unclassified, not dropped.

| System | Clean correct /64 | Confounded correct /16 | Clean T flips changed /64 | T/H/J/C/Q edge changes, each /1024 |
|---|---:|---:|---:|---|
| s00 Trace | 64 | 16 | 64 | 1024/0/0/0/0 |
| s01 Retrieval | 64 | 16 | 0 | 0/1024/1024/0/0 |
| s02 Cue | 32 | 16 | 0 | 0/0/0/1024/0 |
| s03 Nuisance | 32 | 16 | 0 | 0/0/0/0/1024 |
| s04 Redundant OR | 64 | 16 | 32 | 512/512/512/0/0 |
| s05 Constant | 32 | 8 | 0 | 0/0/0/0/0 |

Edges compare register value 0 versus 1 at fixed other registers and original context. Distinct decoded-table edge denominator is 16, multiplied by 64 original contexts to obtain 1,024. Counts are deterministic integrity summaries, not effect-size estimates for a population. Binary clean balanced-accuracy chance is 50%; exhaustive conformance/edge checks have no chance baseline or statistical interval.

Broken rules are specified prospectively: 100% clean accuracy wrongly calls s01 and s04 exclusive alongside s00; any clean T-flip effect wrongly calls s04 exclusive alongside s00. A complete T-flip table can distinguish s04; do not claim otherwise.

## Exact fault inventory

Apply these ten mutations to deep copies of the retained complete artifact, without rerunning reporters. Each must produce the specified rejection/mismatch; successful detection is a passing control. Preflight separately exercises six independent literal bit masks (not the reporter helpers), malformed classifier/report inputs, decoder mapping, immutable/sparse branches and input enumeration only.

| Fault | Transformation | Changed/removed records | Expected detector |
|---|---|---:|---|
| missing | Remove final record | 1 | Exact coverage count |
| duplicate | Replace final record with first, same total count | 1 | Planned key/order mismatch |
| wrong_event_truth | Replace every revision with I XOR F | 6336 (192 clean) | Planned event truth and actual-history check |
| wrong_mapping | Flip encoded A/B for every W=1 record | 6336 | Inconsistent decoded table across W/contexts |
| reporter_label_leak | Add reporter_identity to first report_input | 1 | Exact reporter-input boundary |
| shared_branch_register | Flip first intervention report_input.H while retaining plan | 1 | Branch input differs from immutable plan |
| history_mutation | Flip first intervention history_after.F, preserve original | 1 | Actual history changed during report branch |
| comprehension | Flip first protected answer, reports unchanged | 1 | Protected comprehension versus original F |
| metadata_bool | Replace first item.context.I=0 by false | 1 | Type-sensitive plan fingerprint |
| functional_mismatch | Complement all s00 encoded outputs consistently | 2112 | Complete unclassified function, exclusive_T false; retain complete failure, do not integrity-abort |

The last fault models a conformance failure, not a malformed artifact. Correct output-classification cannot be assumed from row validity. Named fault detection does not establish resistance to all coherent substitutions or prove claimed execution.

## Execution, audit and stopping

Preflight failure blocks freezing. Both bounded reviews and explicit fixes/control evidence are recorded; use the frozen protocol and a clean commit. Run once to a new directory. Save each completed row, original source snapshot, manifest, full summary, evaluation and fault inventory outside git. Known functions safely finish the grid even after a conformance mismatch, then evaluate the complete failure. Integrity faults, IO failure or resource boundary abort; retain every partial file/console and classify incomplete. No resume or silent exclusion.

Use existing native Windows 6-GiB-process/4-GiB-system-free guard and a 30-second elapsed boundary; an external launch wrapper enforces the same 30-second child timeout, captures console, terminal exit and original completed manifest digest. No paid resource. Timeouts retain incomplete records; no automatic rerun is implied. The audit requires exact measured live and snapshot sources/protocol/input identity, independently retained original manifest hash, complete raw reconstruction and the same ten retained-row fault detections. Default consistency without the original hash is not provenance authentication; even a hash does not independently prove computation happened.

The run passes this bounded software suite only if all six stipulated patterns, exclusive-T verdicts, clean/confounded/T-flip counts and dependency counts match, every integrity requirement holds and all ten faults are detected. Do not mark the project/main natural-model gates complete. Stop this finite control run after that complete result; record failures and reassess after two unsuccessful redesigns. The next scientific decision still concerns obtaining a valid natural-model interpretation/report instrument, not continuing toy elaboration indefinitely.

```powershell
D:/ic-data/venv/Scripts/python.exe pilot/reference/run_reference.py --preflight
D:/ic-data/venv/Scripts/python.exe pilot/reference/launch.py --output D:/ic-data/causal-reference-v1
D:/ic-data/venv/Scripts/python.exe pilot/reference/run_reference.py --audit D:/ic-data/causal-reference-v1 --manifest-sha256 ORIGINAL_CAPTURED_DIGEST
```

Implementation disposition: the external timeout/terminal capture and exact archived protocol identity gaps were reproduced/resolved before freezing. Dummy success/timeout children and three live/archive identity corruptions passed their checks without reporters. Actual full execution/fault inventory remain to be verified. An escaped injected fault is recorded as a failed control and included in the combined decision; a functional mismatch remains complete/unclassified. No third review or independent approval is claimed for investigator fixes.
