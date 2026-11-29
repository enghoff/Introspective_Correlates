# Prior work and novelty

Initial bounded search discussed 28 November 2026. The entries below are abstract, model-card, or search-summary leads; read full methods, results and limitations before relying on a novelty claim.

| Work | Relevance |
|---|---|
| [Tsuchiya et al., No-Report Paradigms (2015)](https://pubmed.ncbi.nlm.nih.gov/26585549/) | Distinguishing candidate NCCs from activity needed for reports. Human evidence motivates report-free branches. |
| [Incremental Comprehension of Garden-Path Sentences (2024)](https://arxiv.org/abs/2405.16042) | Tracks semantic interpretation, syntactic reanalysis and attention at disambiguation. |
| [Incremental Sentence Processing Mechanisms in Autoregressive Transformer Language Models (NAACL 2025)](https://aclanthology.org/2025.naacl-long.164/) | Sparse-autoencoder features affecting garden-path readings. |
| [When the LM misunderstood the human chuckled (ACL 2025)](https://aclanthology.org/2025.acl-long.403/) | Human and LLM comparisons on garden-path comprehension. |
| [Language Models Keep Abandoned Analyses (2026)](https://arxiv.org/abs/2610.36797) | Activation patching distinguishes residue of abandoned readings from adaptation after disambiguation; especially close to measuring two histories. |
| [Lindsey, Emergent Introspective Awareness (2026)](https://arxiv.org/abs/2601.01828) | Concept injection and reports, recollection of earlier representations, model variability. |
| [Martorell, Quantitative Introspection (2026)](https://arxiv.org/abs/2603.18893) | Numeric reports track probe-defined states (including focus); activation steering and logit-based scoring. |
| [Dissociating Direct Access from Inference in AI Introspection (2026)](https://arxiv.org/abs/2603.05414) | Challenges inference and confabulation explanations in open models. |
| [Interventional Training Reduces Causal Bypass in In-Context Introspection (2026)](https://arxiv.org/abs/2610.38911) | Addresses correlation versus causal dependency of reports on internal signals. |
| [Open-weight confound-controlled concept injection](https://github.com/mepotts/llm-introspection) | Potential open implementation reference; verify methods and licence. |
| [The Illusion of Insight in Reasoning Models (2026)](https://aclanthology.org/2026.findings-acl.47/) | Alternative accounts of apparent reasoning insight. |
| [Gemma Scope 2](https://huggingface.co/google/gemma-scope-2) | Sparse autoencoders and transcoders for Gemma 3, including [4B IT](https://huggingface.co/google/gemma-scope-2-4b-it). |

The literature already covers causal ambiguity processing and causal self-report experiments. The proposed distinctive contribution is a same-text, matched-final-meaning test of reporting a verified interpretive transition, including discordant assignment/revision controls to challenge causal bypass. No exact precedent was identified in the initial search; this is a provisional novelty assessment. Prioritize citation tracing and full-paper comparison, especially recent 2026 work.

Record each subsequent survey's query, date, source URL, reading depth, methods, evidence, contradictory findings, relevance, licence and replication status. A separate survey should address human insight and ambiguity reanalysis to choose appropriate analogues and controls.

The [2026-11-28 full-text comparison and novelty challenge](novelty-challenge.md) supersedes the initial novelty assessment above. The first pilot tests task feasibility. A report mechanism that distinguishes revision from history retrieval remains the research contribution to test.

The [29 November route reassessment](p4-route-reassessment.md) records the bounded primary-source recheck after v3's failure, its reading/access limitations and the correction of an unsubstantiated external-code MIT assertion. Syntax offers a mechanistic alternative while comprehension remains a separate gate; no published artifact was reproduced or reused.

The [post-screen measurement reassessment](syntax-measurement-reassessment.md) records the 29 November primary-source check of answer likelihood, generated answers and direct linguistic probability measurements, including contradictory 2025/2026 evidence, reading depth, paper versus artifact terms and non-reproduction. It selects one prospective response-readout diagnostic on fresh development material; neither likelihood nor generation is assumed to reveal internal meaning.

After that diagnostic's frozen closure, the [native predictive-syntax proposal](native-syntax-benchmark-proposal.md) records a bounded recheck of the original continuation-proxy methods and their candidate-mass, punctuation and comprehension limitations. No external code/data/SAE was imported. Its [independent design critique](reviews/native-syntax-v1.md) limits a possible pass to specified native prediction contrasts, with lexical/marker alternatives, separate provenance assumptions and the original introspection gates retained.

The [post-native reassessment](causal-reference-reassessment.md) records a bounded 29 November primary-source survey of causal abstraction, compiled reference mechanisms and backup-path failures after the native proxy closed. It distinguishes direct methods/limitation reading, paper/code terms, unknown reproduction status and toy-to-natural-model transfer. It selects an authored finite reference-control suite for independent method development, not another model capability claim or a replacement for semantic/history/report gates.

The subsequent [conditional published-task case](natural-model-feasibility.md) and [pinned reproduction ledger](published-qa-reproduction-case.md) revisit Hanna/Mueller's exact base-Gemma-2-2b QA precedent after those routes closed. Depth: preprint v1 §§6/E/H/I, immutable author source/generator/README and two actual public CSVs. A [subsequent follow-up](published-qa-provenance-followup.md) directly retrieved the proceedings PDF after web-reader timeouts, read/rendered the relevant actual pages and checked three public branches. Relevant QA methods/tables agree; all three branches share a data tree lacking the named default CSV. Exact paper execution remains unidentified from this bounded record. No local natural-model reproduction or new novelty conclusion. Contrary evidence includes weak QA/continuation mechanism reuse and low-mass relative reversals. The bounded model-free source audit exposed the absent default and conditional accounting discrepancy; do not attribute these to published numerical results without the actual paper snapshot. The pinned README explicitly declares MIT, correcting the earlier caution about absence of a declaration; scope/notices and adapted-data/external-asset terms remain distinct. Official Gemma files are gated and were not requested.
