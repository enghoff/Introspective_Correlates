# Published QA reproduction: decision and identity ledger

29 November 2026. **Do not launch a pretrained experiment from the current specification.** The reviewed conditional case identifies a relevant published QA precedent, but the pinned checkout lacks its default dataset and leaves important execution identities unresolved. The [model-free source audit](results/published-qa-source-v1/README.md) reproduced a denominator discrepancy for the available mixed dataset. This is a specification problem, not a failed Gemma experiment or a demonstrated error in the paper.

## Question and decision

The candidate question is: does the published base-Gemma-2-2b garden-path QA result survive an identified local implementation and complete eligibility accounting? It is not whether increasing model size rescues the closed Qwen screens. This particular precedent was in the literature record before the failures, but revisiting it now is selected development after those failures. No independent-selection claim is made.

The [independent case review](reviews/natural-route-case-v1.md) supports preparing this question, not launching it. Binary QA performance alone leaves early-state measurement, final convergence, causal history, persistence and report specificity unresolved. The paper also reports weak reuse of continuation features for QA; its appendix warns that a relative continuation reversal can leave both nominated tokens improbable. These are direct warnings against treating relative ranking as verified interpretation. [Preprint v1, §§6 and E.2](https://arxiv.org/html/2412.05353v1).

Alternatives considered: a larger model under the old Qwen instruments would violate the closed ladder; continuing finite controls would elaborate a completed software exercise; an SAE/probe replication would add access, causal-alignment and resource requirements before baseline task fit is established. A documented baseline case is the cheapest remaining decision work. Its failure to become identifiable must be recorded rather than repaired by checkpoint/format shopping.

## Reproduction identity ledger

| Component | Verified evidence | Unresolved requirement |
|---|---|---|
| Paper | Hanna/Mueller arXiv `2412.05353v1`, §§6/E/H/I read; official NAACL 2025 PDF subsequently retrieved and relevant pages visually compared; [follow-up](published-qa-provenance-followup.md) | Relevant QA methods/tables agree, but no exact default-data/operation identity is recovered. This is not whole-paper equivalence. |
| Author source | Commit `3ea8380a08e6ea601cf65f1b624f74ef29fc765b`, tree `ffc36411eccfd98f216791a2b8dfe08177a9c194`; original byte hashes and Git blobs retained | This is an immutable inspected checkout, not an established executable snapshot used for the paper. |
| Default data | `data_csv/garden_path_samelen_readingcomp.csv` named in source and README; absent from the complete pinned tree. Path-filtered public commit-history query at the pin returned an empty list. | Locate an authoritative artifact identity or acknowledge a prospective adaptation. Empty path history is not proof that no private/other-branch historical file exists. |
| Available mixed data | `garden_path_readingcomp.csv`: 144 rows, 72 True and 72 False ambiguity flags, 48 rows per construction; five columns | Not an automatic substitute for the absent default. Original adaptation/underlying-source terms and exact paper use need resolution. |
| Available contrastive data | `garden_path_samelen_readingcomp_contrastive.csv`: 72 all-True rows, 24 each NPS/NPZ/MVRR; seven columns | Not automatically the missing default. Loader uses complete sentence and final question columns; the two contrastive sentence columns are ignored by baseline loading. |
| Eligibility | `load_examples` creates No/Yes questions per row if both answer tokenizations have length one; main skips False ambiguity rows. Fixture exercises both available layouts. | Actual pinned tokenizer may change eligibility; retain every source-row reason and both question IDs. Establish dependent family/group identities before uncertainty calculations. |
| Prompt/tokenization | External AutoTokenizer is requested with `add_bos_token=False`; sentence uses tokenizer defaults, questions get one leading space with special tokens disabled; separately tokenized tensors concatenate. Answers are space-prefixed No/Yes with special tokens disabled. | Actual tokenizer/config/BOS behavior, token IDs, joint-string versus concatenated-token equivalence and causal boundary remain unmeasured. Stub call checks are not actual tokenization. |
| Score | Source compares final-position correct versus incorrect `embed_out` values with strict `>`; tie is incorrect. No-intervention branch is independently exercised with synthetic values. | Source's Gemma default coexists with `embed_out`/`gpt_neox` paths and commented Gemma alternatives. Actual nnsight alias behavior, dtype and projected-versus-canonical operation require identification. |
| Quantization/device | Source builds a 4-bit BitsAndBytesConfig but does not pass it to the Gemma LanguageModel constructor; actual path specifies CUDA/eager without a dtype pin | Do not infer 4-bit paper execution from the unused object. Local CPU BF16 would be a declared adaptation until equivalence is established. No CUDA/device grant is inherited. |
| Dependencies | Source imports the external dictionary submodule unconditionally, even for baseline, and includes SAE paths | Baseline case excludes SAEs/probes/PTB/annotation services. A standalone authored baseline would differ from this entry point and must say so. Do not install the full stack merely to reproduce the imports. |
| Denominators | Mixed file with stub single-token answers: 288 loaded, 144 evaluated; all-correct stipulated evaluation prints 144/288 = 50%, versus 144/144 = 100%. All-True file: 144/144 = 100%. | No inference about the paper's published accuracy. Future reports must give raw rows, eligible paired rows, evaluated questions and per-stratum exclusions, not only source console aggregates. |
| Model | Published candidate is base `google/gemma-2-2b`; official catalogue pin `c5ebcd40d208330abc697524c919956e692655cf`, manual gate, 2,614,341,888 F32 parameters | Actual config, tokenizer and weight-file names/hashes are not acquired. Gemma 3 and IT are different candidates. No production scorer is qualified. |

Source-level fixture ratios are deterministic arithmetic, with no sampling interval or chance baseline. A future balanced binary QA measure has nominal 50% guessing; paired questions are dependent. Do not attach independent-binomial uncertainty to all questions or treat 24 authored rows per construction as 24 independent ambiguity families without establishing grouping. No local pretrained QA output has been read.

## Access and terms manifest

| Artifact | Scope/status | Acquisition decision |
|---|---|---|
| Official Gemma checkpoint | [Official model](https://huggingface.co/google/gemma-2-2b) and [catalogue](https://huggingface.co/api/models/google/gemma-2-2b) inspected without authentication. Account-holder agreement required; not accepted/inherited here. | No config/tokenizer/weight file request, credential lookup, terms acceptance or mirror bypass. Before acquisition: owner-authorized access through the official route, exact files/terms/revision/bytes/destination and reviewed loading plan. Do not request credentials in chat. |
| Author repository | Pinned README says “We release our materials under an MIT license.” Root LICENSE is absent in this tree; declaration is real evidence and corrects the earlier overly broad caution. | Inspected source/data retained outside git for this audit. No author code/data is distributed with this project. Establish coverage/notices and adapted-data provenance separately before incorporation. |
| External assets | SAP/original stimuli, submodules, SAEs, probes and Penn Treebank have distinct origins and potentially distinct terms | None is authorized or required by this baseline decision work merely because linked from the README. No downloads or service credentials. |

The historical decision saying the MIT claim was unsubstantiated remains part of the audit trail; the new pinned declaration supersedes that factual uncertainty. It does not establish blanket rights over inherited/external materials. This record does not make a legal conclusion about ambiguous coverage.

## Loader/resource decision requirements

No loader fit or throughput has been measured. Catalogue parameter arithmetic: F32 10,457,367,552 bytes; BF16 5,228,683,776 bytes. The 6-GiB process guard is 6,442,450,944 bytes, leaving 1,213,767,168 bytes (about 1.13 GiB) before framework, conversion, buffers, activations and output allocations. This is deterministic allocation arithmetic, not an estimated peak or runtime guarantee. The tiny diagnostic's sampled memory is not a pretrained-loader estimate.

A future loader case must list unique/tied parameter and buffer bytes from actual configuration/index, largest tensor/shard, mmap versus private allocations, conversion copies, temporary state dictionaries, framework baseline, sequence length, attention/cache and output precision/storage. It must identify whether the pinned dependency path can initialize without a duplicate model and convert/load incrementally. No full F32 model followed by BF16 conversion, silent quantization, automatic offloading or wider allowance is authorized. Do not write a production adapter before the scientific case is settled.

Retain existing four-thread local CPU scope, 6-GiB process and 4-GiB system-free guards. Before a model attempt, freeze a wall-time ceiling justified by a measured, separately bounded startup/single-input feasibility stage; do not borrow the tiny diagnostic's 30 seconds or assume the inherited 840-second guard proves fit. The launcher must kill/reap/capture on timeout/resource stop and preserve incomplete outputs, console, exit, source/config/environment identities, elapsed time, sampled private/working memory and original manifest digest. Exceptional-capture limits in the old reference launcher must not be silently inherited. Resource interruption ends the specified attempt; no fallback or automatic retry.

## Prospective scientific protocol requirements and outcome table

No numerical target is frozen yet: exact source dataset, published denominator and execution identity must be settled first. Do not invent a replication tolerance from rounded paper percentages or tune it after local outputs. Freeze one model/revision, one dataset/eligibility list, one prompt/tokenization operation, one score/tie rule, all strata, paired-question unit/family grouping, uncertainty analysis and known-answer/null/broken controls before inference. Preserve raw logits/projections as applicable, full answer-token probabilities and all exclusions, rather than interpreting binary order as semantic state.

| Outcome | Next decision |
|---|---|
| Exact artifact/operation cannot be identified | Record exact reproduction as unavailable from the supplied public snapshot. A declared adaptation needs its own substantive case and review; do not silently replace the absent file. |
| Access/terms unresolved | No acquisition. Continue publicly inspectable specification work; a concrete owner decision is required only when the scientific/resource case warrants it. |
| Loader/control failure | Preserve incomplete evidence; instrument/resource failure, not negative model comprehension. End the specified attempt. |
| Complete result misses a future frozen replication criterion | Close that specified reproduction case; no checkpoint or answer-format ladder. |
| Complete result meets that criterion | Only consider a separately reviewed fresh comprehension qualification. P4/P5 remain unmet; no common mechanism, report validity or introspection claim. |

The [bounded proceedings/public-branch follow-up](published-qa-provenance-followup.md) is complete. The relevant paper methods/tables agree; main, CR and gemma share a data-directory tree lacking the default. Exact executable replication remains unidentifiable from that bounded record, not proven unavailable everywhere. Stop this documentary search rather than infer unpublished counts or substitute a file.

Next independent action: assess one explicitly declared adaptation case with exact available data, truth/shortcut audit, dependent units, canonical-versus-projected operation and local resource dependencies. Establish its decision benefit before a concrete official-access request; no model is authorized merely by drafting it. No external author contact is authorized by this task.
