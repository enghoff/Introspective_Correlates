# History-dependent sequence preferences v1: development protocol

29 November 2026. Pre-inference specification; the clean freeze commit is recorded in the plan before scoring. This is a development assay of historical textual influence under the [reviewed case](reviews/history-access-case-v1.md), not independently measured semantic revision or a reopened native-proxy qualification. No reports, donors, cache edits or main-study qualification.

## Question, units and fixed input construction

Question: does earlier text change subsequent comma-placement sequence preference in a controlled, stable way that survives the specified punctuation/local-string challenges, enough to retain a candidate assay for considering a separate causal specification? Surviving these contrasts does not eliminate every punctuation/format explanation. The null reference for every contrast is zero nats. Two target strings are not exhaustive binary outcomes; there is no 50% chance reference for their log-probability difference.

Use four prime families and four **different** target families in `pilot/syntax/priming-data-v1.json`. All 16 crosslinks are included, with no diagonal exclusions. The eight underlying lexical families never exchange prime/target roles, resolving the first proposal's shared-family ambiguity. They are authored development material, not a random population sample or confirmation set. Do not infer sixteen independent histories or 256 independent trials. Inspect grammar and content-word separation before any scientific output.

For each prime family, let s/v/u/n/m/p be subject, ambitransitive past verb, intransitive past verb, noun phrase, main-clause predicate and anaphoric main-clause subject pronoun. Exact ASCII templates, including spaces/capitalization/punctuation:

| Condition | Prime |
|---|---|
| GP | `While {s} {v} {n} {m}.` |
| NB | `While {s} {u} {n} {m}.` |
| CUE | `While {s} {v}, {n} {m}.` |
| NC | `While {s} {u}, {n} {m}.` |
| TB | `While {s} {v} {n} {p} {m}.` |
| NOM | `While {s} {v} they {m}.` |
| NOM_NB | `While {s} {u} they {m}.` |
| PASS | `While {s} was {v} {n} {m}.` |

TB is a natural-language operational comparator, not a known-positive semantic instrument. PASS deliberately preserves the local v+n string while passive syntax changes its role licensing. It is a diagnostic, not a perfect lexical/auxiliary/discourse match. No intransitive passive counterpart is manufactured, since that would make an ungrammatical control. NOM introduces pronoun/number/discourse differences. These residual alternatives limit interpretation even if the numerical gates pass. GP is initially object-compatible, not evidence that the model adopted that reading. NOM has an unclear pronoun referent; TB permits competing antecedents. Objectless filmed/searched/watered/stirred have contextual usage differences. Formatting, pronoun/discourse and passive-auxiliary interactions can jointly produce positive contrasts without retrieval of a former interpretation; ordinary no-prime baselines cancel from these interactions.

Each target family supplies the strings `While {s} {v} {n},` and `While {s} {v}, {n}`. Both are deliberately incomplete, acceptable intended prefixes, not complete sentences. They have the same words and one comma; no terminal EOS/period is added. Append each as a continuation beginning with the single literal separator space after the prime. No ChatML, instructions, question or metadata enters model input. Conditions, IDs, expected directions and pass gates stay in the evaluator.

## Measurement and arithmetic controls

Joint fast-tokenization of the entire prime plus separator plus target, using the existing pinned Qwen1.5 tokenizer and no special tokens. Continuation boundary is at the end of the prime, so its leading separator space belongs to the continuation. Prefix IDs must remain unchanged; exact decode must reproduce input bytes; no token may straddle the boundary. Score all continuation tokens at predecessor logit positions, including the first token from the final prefix position. A boundary failure blocks the fixed instance before inference; no separate-token fallback or dropped first token.

Canonical no-cache model.forward on the entire sequence, existing CPU BF16/eager profile. Save available selected raw BF16 vocabulary projections before normalization/validation, then FP64 log-softmax and summation of the actual continuation-token probabilities. No adaptive length normalization or candidate-token substitution. Every full-vocabulary normalization residual must be <=1e-10 nats. Reconstruct scores from saved tensors/IDs/offsets independently. Exact cache-copy preflight is supporting numerical evidence only; no cache is used to score this batch.

Before scientific outputs, known tabulated logits must recover token scores/L/A/B; identical cell values yield exactly zero history contrasts; swapping the two target strings reverses signs. Reject wrong causal positions, dropped first target, prime-token inclusion, changed masks, nonfinite metadata and inconsistent aggregate labels via fixed model-free fixtures using the actual reducer/auditor. Type-preserving JSON comparisons reject Boolean/integer substitutions in causal layouts, execution profiles and summary gates. Tiny artifact fixtures substitute tokenizer layout/model-file identity and do not execute the production measurement path; actual source, pinned tokenizer and original raw/digest evidence remain necessary. Retained selected logits are not an independent execution trace or a defence against coherent fabrication plus a newly trusted digest. Tokenization preflight covers all planned strings. Four repeated scientific calls (two designated prime–target–condition links, both strings) must have exact raw projection/score equality; account for every repeat. Synthetic arithmetic positives do not qualify a model mechanism.

## Contrasts and continuation decision

For each prime–target link, L_c is logP(first target string | c) − logP(second target string | c), in nats. Define:

- A=(L_GP−L_NB)−(L_CUE−L_NC), the core history interaction.
- B=(L_TB−L_NB)−(L_CUE−L_NC), the true-object operational comparator.
- N=(L_GP−L_NB)−(L_NOM−L_NOM_NB), the nominative-case diagnostic.
- P=L_GP−L_PASS, the difference between the core and a PASS-substituted interaction with all other cells held fixed. It challenges local-string sufficiency; auxiliary/discourse differences remain.

Lead with the exact 16-link grid mean, every prime-family and target-family mean, and all eight delete-one-family means for each contrast. No population confidence interval or significance claim; four families per axis are a feasibility description. Do not interpret A/B as a meaningful fraction or establish that GP actually held an object interpretation.

Practical gate, fixed before output: each of A/B/N/P has overall mean >=0.10 nats and **every** delete-one-prime and delete-one-target mean >=0.05 nats. This guards against one family supplying the entire effect, but does not require uniform positive effects: prime means -0.20/+0.20/+0.20/+0.20 nats pass at overall +0.10 and minimum deletion +0.0667 nats. Report all family means and call this leave-one-family robustness, not uniform positivity. The 0.10-nat threshold is a smallest effect worth a later intervention, corresponding to exp(0.10)=1.105 in the relevant sequence-odds contrast (a ratio of odds ratios for A/B/N); it is not a 10.5 percentage-point accuracy change. The engineering preflight tolerance is at most 0.0008 nats across eight sequence-score components, below 1% of 0.10 nats. That tolerance on two inputs is not a universal numerical error bound.

| Outcome | Fixed disposition |
|---|---|
| Arithmetic, token-boundary, identity-repeat or raw-artifact failure | Preserve all available data; invalid measurement, no scientific interpretation |
| Resource interruption | Preserve incomplete batch; no data-driven exclusions, fallback or automatic rerun |
| Valid computation; B fails | Close this finite assay instance as operationally unqualified |
| B passes; any A/N/P magnitude or leave-one-family robustness gate fails | Close as weak/inconclusive/alternative-compatible; no added families, wording/token/model search |
| All gates pass | Retain a candidate sequence-preference assay that survives the prespecified contrasts; only consider a separately reviewed causal carrier specification |

## Ledger, resources and later causal relevance

All 16 links ×8conditions ×2comma-placement strings = 256 unique calls, plus 4 prespecified repeats = 260. The earlier 300-call six-family proposal is superseded prospectively by this disjoint-family specification, before scientific outputs. No exposed qualification families or author datasets/code are reused. Every input and source byte must be pinned before freezing; all 256 inputs must pass grammar/overlap/token inspection. Record any failed pre-inference input construction, not silent replacement after outputs.

Use existing Qwen2.5-1.5B-Instruct revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306/weight digest, four-thread CPU BF16, seed 1729/eager/no-cache and existing memory guards. The real-tokenizer preflight passed all 256 unique inputs and four repeats: 4,906 processed input tokens, 1,948 scored target tokens, longest sequence 22 tokens, 591,942,656 raw BF16 projection bytes before small headers. Encoded-plan fingerprint `26416294f4291dff109defafc8980edd9859c11f96a0e6615044b5fedc893ddf`. The eight-forward engineering batch scored 60 processed tokens in 2.656 seconds; a token-linear planning extrapolation gives about 217 seconds scoring plus 11 seconds startup. Doubling that scoring estimate gives about 445 seconds total. This is a planning sensitivity, not a guaranteed speed or memory bound. Free D: storage measured 109,831,401,472 bytes before the freeze.

The actual outer launcher kills/reaps at **840 seconds**, including startup. The inherited watchdog samples every 0.2 seconds and stops at process working/private memory >=6 GiB or system free memory <4 GiB, with its own 840-second elapsed bound; it reports exit 75. No new allocation, precision/model fallback or bound extension. Preserve incomplete data and terminal capture on interruption. Use `pilot.reference.launch.launch` with explicit timeout 840; its known exceptional-terminal-capture limitation remains. Verify actual console/digest/exit/reaping separately. The scientific scorer itself uses no cache; engineering cache-copy claims are restricted to the completed two inputs.

A later causal question would compare access to NP versus main-clause states with matched punctuation-donor and same-role controls. It must specify donor/recipient token alignment, residual recomputation versus copying rotated keys, recipient positions, first-target logits and identity/full-versus-cached checks. Success here does not authorize such an edit, show a retained semantic revision, or explain an introspective report. Stop this assay after the declared instance rather than turning it into an indefinite auxiliary programme.
