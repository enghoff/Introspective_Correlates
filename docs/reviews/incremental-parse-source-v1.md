# Incremental-parse supplied-source result: independent review

Reviewer: fresh delegated Codex reviewer `/root/incremental_parse_source_review`.

Date: 30 November 2026. Reviewed repository base: `53ad7db8a3809c949b041b8937227131e7c7c6a7`, plus the named authored case, prior review and source-result files identified below. This file is a separately authorized archival write after completion of the read-only review. It preserves that checkpoint and the investigator's answers; it is not another review cycle or review of subsequent development.

## Exact initial review prompt

```text
Fresh bounded read-only source-result critique under D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md. Read skill, AGENTS, docs/incremental-parse-instrument-case.md, docs/reviews/incremental-parse-case-v1.md, docs/results/incremental-parse-source-v1/{README.md,manifest.json}, docs/qualification-methods-synthesis-v1.md as needed. Base53ad7db plus named authored docs, result files held stable. Independently inspect retained pinned author text at D:/ic-data/incremental-readout-case-v1/author-source/ca0e2c45259dcb801368dbfa3b3c725bd8ea71c2/: manifest names12source/README/config files and tree/branchJSON. Prioritize src/gpt2.py,src/architectures.py,src/transition.py,src/parse.py,README.md,src/utils.py and one StackActionProbe config. No author-code imports/execution, model loading/inference/fitting, downloads, dataset-record reads, outside communication or writes. Standard-library AST and byte hashing allowed; do not install anything. Question: do actual sources support incompatible-AS-SUPPLIED for proposed online prefix-beam measure, while recognizing valid causal fullsentence encoding, new-node tree changes and label-free hypothesized beam versus teacher-forced gold trajectories? Challenge overbroad closure/unsupported leakage and runtime claims; independently verify signature mismatch and absence of a live-prefix return API, score normalization and symbolic attachment/pruning account. Check source file/blob identities and scope/terms/missing-dependency claims. This is not a model or paper-result failure, not rejection of all structural probes, not gate approval. We will not repair authorcode or launch outputs; a future authored online instrument would need a new concrete staged contract. Return prioritized findings/corrections/finite disposition, exact snapshot/hashes/commands and which paths actually inspected. Keep exact prompt/response for separately authorized archival. No new independent reviewer cycle unless validity-critical correction requires it.
```

## Exact subsequent investigator messages

Pending-attachment clarification delivered during the review:

```text
Additional conceptual check while result files held stable: a stack leaving B unattached before future W is compatible with delaying object attachment as well as a future new-clause-subject reading. Source README symbolic trace only says 'pending' and does not classify it as positively Z. Please challenge any inference that object-committed versus pending is already a partition into adopted NP versus Z meanings. I am preparing a separate no-inference estimand contract; no result-file edits or new architecture/model selection while your review is active.
```

Root-tree reconstruction delivered after the completed review response:

```text
Investigator independently reproduced root-tree reconstruction from retained flat metadata (Git mode/name/NUL/binary hash serialization, directory sort suffix), all 16 tree objects including root; every listed subtree identity matches and root equals branch commit tree1b9f8c46f0e12e7aab50ff815417b861180f07fa. tree response top-levelsha equals query commit ca0e2c..., so manifest.tree is a real mislabeled metadata field. Will correct manifest to root_tree_sha1 plus explicit tree_response_sha/query_ref after your checkpoint, retain raw archives, and record your finding/reproduction. No result files edited while review active. Separate new estimand contract drafted outside your checkpoint; no inferred review of it.
```

## Complete reviewer final response

The following is the completed response verbatim:

**Disposition: incompatible as supplied for the proposed online prefix-beam measure.** The inspected sources support this bounded interface finding. They do not establish a model failure, a paper-result error, rejection of structural probes, or any study-gate approval. Two clarifications should accompany archival: distinguish the actual root-tree identity from the retained API reference, and explicitly prevent “pending attachment” from being interpreted as positive Z meaning.

1. **The missing boundary return is decisive and verified.** `GPT2_extended.parse_beamsearch` (`src/gpt2.py:307–637`) internally maintains hypotheses, word-synchronous continuations and pruning queues. Its only `return` is `return endstates` at line 637; AST inspection found no yields. Terminal acceptance requires exhausted transitions and the supplied sentence length. Lines 505–509 empty the buffer when `num_shifts == sentence_len`. A call on a truncated prefix therefore requests closure of that prefix as the whole supplied sentence. It does not expose the continuing sentence’s live beam before closure.

   Returned terminal states contain action histories and action scores, but extracting an early history from terminal survivors conditions which histories remain available on subsequent processing. That is not recovery of the original live boundary distribution. The README’s claim that the utility decodes incrementally is compatible with incremental internal computation; it does not supply the missing observation API.

2. **Pending is not a positively identified Z interpretation.** The symbolic attachment account correctly shows irreversible commitment within one ArcStandard trajectory: Right-Arc attaches top B under V and removes B (`transition.py:765–767`); retaining B until W exists permits a later Left-Arc attachment under W (`762–764`). A different surviving hypothesis is necessary after commitment.

   However, leaving B unattached is compatible with delayed object attachment, a future subject attachment, other heads, or underspecification. The trace demonstrates reachability and pruning consequences, not a validated partition into adopted NP versus Z meanings. The current wording mostly preserves this distinction by saying “might” and “pending”; add an explicit sentence before any future estimand uses those categories.

3. **The normalization account is sound, with one useful precision.** StackActionProbe produces a log-softmax over its three action classes (`architectures.py:271–272`). The decoder then filters for legal actions (`gpt2.py:438–452`) and applies an additional root-related rejection (`456–461`) without renormalizing. It accumulates action log scores, prunes continuations and states, and ranks outer hypotheses by `-cont.log_prob`. There is no declared NP/Z partition, normalization across that partition, calibration, or accounting for omitted beam mass.

   Thus “not calibrated interpretation probabilities” is justified. Avoid saying that there is *no normalization at all*: local action normalization exists; the missing quantity is the proposed interpretation-level measure after legality filtering and search.

4. **No demonstrated future leakage or gold-answer leakage in the nongenerative beam path.** Full-sentence causal encoding is not itself evidence of future leakage into an earlier vector. StackActionProbe selects its two vectors from the hypothesized stack (`architectures.py:307–336`), and `parse_beamsearch` receives no gold tree. `ParserState_dec.to_batch` constructs the field named `gold_tuples` from `self.action_tuples`; here that history is generated by decoding. The field name does not establish evaluator-truth contamination.

   Conversely, `batch_step_eval` uses supplied trajectory tuples and supervised action targets (`architectures.py:274–305`; `transition.py:693–712`), while `utils.head_indxs_to_states` explicitly constructs gold trajectories. These are distinct paths. Neither gold-supervised training nor teacher-forced trajectory scoring automatically invalidates the label-free hypothesized beam. External stack memory, learned priors and neural selectivity remain unresolved empirical contributions.

5. **The static signature discrepancy is verified and properly bounded.** The `gen_counterfactuals` definition at `gpt2.py:120` has neither `output_probs` nor `**kwargs`. The call at line 587 supplies `output_probs=False`. AST inspection independently reproduced the mismatch. No runtime execution occurred, and the default `generative=False` route does not enter this call. Retain the existing distinction between a source-level discrepancy and an observed runtime failure or paper-execution claim.

6. **Correct the tree identity field, while preserving the raw archive.** All **12/12** retained file byte counts, SHA256 values and Git blob SHA1 values match both the result manifest and retained tree entries. These are deterministic identity checks, with no sampling uncertainty or chance baseline.

   The manifest’s `"tree"` value is currently the commit SHA, `ca0e2c45259dcb801368dbfa3b3c725bd8ea71c2`. The retained `tree.json` also reports that value in its top-level `sha` and request URL. In contrast, `branch.json` identifies the commit’s root tree as:

   `1b9f8c46f0e12e7aab50ff815417b861180f07fa`

   I independently serialized the root’s direct entries using Git tree-object ordering, modes, names and referenced object bytes, then SHA1-hashed the resulting Git object. It yields exactly `1b9f8c46f0e12e7aab50ff815417b861180f07fa`. The same reconstruction matched the retained `src`, `data` and NP/Z subtree identities. Record the actual root tree separately from the retained response/reference value; do not silently edit `tree.json`.

7. **Dependency and terms claims remain appropriately limited.** The retained tree has 282 entries and reports `truncated=false`. The five named train/validation/test input paths are absent. `datasets.py` expects split JSON and CoNLL-X paths; preprocessing uses supplied annotations and gold transitions. This establishes missing distributed inputs, not that the authors lacked them or that the local environment cannot run dependencies.

   The root has `Dockerfile`, `README.md`, `configs`, `data` and `src`; the complete retained path inventory contains no licence/notice-named file. The README provides attribution but no explicit code licence. That supports unresolved reuse terms, not a prohibition on source inspection or independently authored development. NP/Z CSV identity was checked through tree metadata only; I did not read its records.

A future authored online instrument requires a new concrete staged contract: boundary timing, partial-structure alternatives including an unresolved category, score aggregation, legality conditioning, pruning/missing-mass treatment, and controls separating current neural evidence from retained evaluator history. The present result does not supply those definitions. There is no validity-critical disagreement requiring another reviewer cycle; apply the bounded provenance and wording corrections and close this supplied-source instance.

**Review provenance and scope.** Reviewer `/root/incremental_parse_source_review`, 30 November 2026. Observed repository HEAD `53ad7db8a3809c949b041b8937227131e7c7c6a7`; the case, prior case review and result directory were untracked. No writes, author-code imports/execution, model loading, fitting, inference, installations, downloads, dataset-record access or outside communication occurred.

Substantively inspected: complete `src/gpt2.py`, `src/parse.py`, `src/utils.py`, source README, NP/Z README and the named StackActionProbe layer-2 configuration; relevant IncrementalProbe, AttentiveProbe and StackActionProbe sections in `src/architectures.py`; `ParserState_dec` and ArcStandard sections of `src/transition.py`; selected dependency/preprocessing lines in `src/datasets.py` and `src/preprocess.py`. Parsed AST method inventories for `gpt2.py`, `architectures.py`, `transition.py` and `utils.py`. All twelve manifest files were byte-hashed; hashing or keyword scanning the remaining files is not a claim of full substantive code review. Parsed the complete retained branch/tree JSON metadata. No new literature reading or paper reproduction occurred.

Reviewed input SHA256 identities:

| Input | SHA256 |
|---|---|
| Case | `3b676093450ecdb10c621f321374af05f9296d318e22ed68976032eb4b502e6a` |
| Prior case review | `90c7946a7084abb952f51002f16269d52b8106e927d925eb19a196c29f5aac69` |
| Result README | `a9b6fdcbd2a7205267f4b9ecd89153c5ff49dc065460102583cac8bb867a9234` |
| Result manifest | `c41b19761fab10d289dbd82d1e4642f2ebbfca7b5108662be006a1fad2391792` |
| Methods synthesis | `9a84a909e1da45e9612cc943acbb48586134154c48fe483324405c8bfb2c9eed` |
| Retained `branch.json` | `6002172cad812aea77f57693b359a64743ecafc165552d3519cd6e61acdba421` |
| Retained `tree.json` | `c721a436b0e742691159c32e73272ac1dc2e1f5ec6c7fd54cd930dbf2243f16e` |

Commands used were `git rev-parse HEAD`, `git status --short`, `Get-Content -LiteralPath …`, source-line selection with PowerShell, and standard-library Python supplied through `@' … '@ | python -`. The Python checks used `Path.read_bytes()`, `hashlib.sha256`, `hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b)`, JSON metadata parsing and `ast.parse`/`ast.walk`. Canonical tree checks hashed `b"tree "+str(len(payload)).encode()+b"\0"+payload`, with direct entries sorted by Git name ordering. One supplementary scan initially failed on Windows’ default CP1252 decoding; rerunning it with explicit `encoding="utf-8"` completed. No author code was invoked.

The exact initial review prompt and parent’s later pending-attachment clarification are retained in this conversation for separately authorized archival; this response is the complete review.

## Investigator answers and archival scope

All findings accepted. Correct the manifest's actual root identity separately from the retained API response SHA and query commit, preserving raw tree/branch archives. The investigator independently rebuilt all 16 tree objects and matched every subtree and the root; this corroboration is reported in the exact subsequent message above and is not represented as an additional reviewer execution.

Explicitly state that pending attachment is not positive Z identification and that local action log-softmax is not calibrated NP/Z mass. Preserve the nongenerative path's absence of supplied gold trees, the distinction between causal full-sentence encoding and demonstrated future leakage, and the static-only status of the optional generative signature mismatch.

Close the supplied source instance as incompatible for the proposed online measure, with no author-code fixes or model run. The separately drafted `docs/incremental-interpretation-estimand-v1.md` is investigator development outside this completed review; no independent review or approval of it is inferred.

This archival authorization permits only this review-file write. It does not authorize a new source-review cycle, browsing, author-code execution, inference or other edits. The read-only statements in the preserved response describe the completed review; this subsequent archival write is explicitly distinguished here.
