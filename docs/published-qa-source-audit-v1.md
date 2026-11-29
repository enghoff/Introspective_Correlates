# Published QA source audit v1

29 November 2026. Model-free reproduction specification work after the [conditional-case review](reviews/natural-route-case-v1.md). This is development error analysis, not a model experiment or independent review of the forthcoming audit script. Source and CSV contents have already been inspected; no natural-model outputs are involved.

Question: does the immutable public author checkout specify an executable baseline and account for evaluated rows consistently? The outcome determines whether an exact reproduction protocol can be drafted from this checkout alone. Stop after one fixed source/eligibility/accounting audit; retain discrepancies rather than repairing external code or substituting datasets.

Pin GP-mechanisms commit `3ea8380a08e6ea601cf65f1b624f74ef29fc765b`, tree `ffc36411eccfd98f216791a2b8dfe08177a9c194`. Original source/data bytes are archived outside git at `D:/ic-data/natural-case-source-v1`; verify SHA256 and Git blob identity before extracting any code. No external imports, pretrained model, tokenizer, CUDA operation, SAE, probe or annotation service is executed. Generated records and external materials stay outside git; retain small hashes and findings.

Prospective checks before executing the fixtures:

- The default dataset argument is compared with the complete pinned tree. Its absence is a reproduction-specification failure, not a model failure. Available CSVs are inventoried separately; neither automatically substitutes for the default.
- Execute only the pinned `load_examples` function with finite tokenizer/device stubs. Every admitted source row must produce its paired No/Yes questions; a deliberately two-token answer must reject the row. Both five- and seven-column layouts are exercised. Tokenizer calls must retain the source's sentence default-special-token behavior, single leading question space and disabled question/answer special tokens. These checks do not verify actual Gemma tokenization or concatenation equivalence.
- Execute the pinned main-loop accounting slice with all evaluated answers stipulated correct and a one-unit logit difference. The all-ambiguous fixture must report correct/evaluated = 1. The mixed fixture is expected to expose correct/loaded versus correct/evaluated; capture both denominators and exact console text. This is a test of source arithmetic, not an accuracy estimate.
- Execute the pinned no-intervention `eval_example` function with synthetic logits: strict positive difference succeeds, negative and exact tie fail; indexing must use the final prompt position. A wrapper exposing only `lm_head` must raise on the source's `embed_out` access. These are interface seam checks; they do not demonstrate that an actual nnsight Gemma wrapper lacks aliases.

All fixture expectations are deterministic, with no sampling uncertainty or chance baseline. Binary answer guessing would be 50% in a future model study, but stipulated fixture answers are not such a study. A discrepancy blocks a claim of an exact executable reproduction from this snapshot; passing interface fixtures does not qualify task semantics, resource fit or P4/P5.

Run the authored auditor with the archived source directory; it imports no author module and executes only hash-bound AST slices after inspection. Retain script hash, source hashes, complete fixture outputs and command. Any changed source, eligibility or scoring operation needs a new versioned record. Do not silently fix this checkout and call the result an exact replication.
