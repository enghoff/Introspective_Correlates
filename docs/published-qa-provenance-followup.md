# Published QA case: proceedings and branch follow-up

29 November 2026, after committed audit `e3573a3`. **The relevant proceedings methods agree with the preprint, but the exact default data/operation identity remains unresolved in the checked public branches.** This is a bounded documentary finding, not a failed model replication, claim of paper error or exhaustive history search.

## Scope and source identity

Question: can the published paper or another public author branch resolve the missing default CSV and execution identity before drafting a reproduction target? Stop after the relevant proceedings sections and the public branch/release/tag inventories. No author contact, inference, credential lookup, model-file request or access acceptance.

The web PDF reader timed out; direct unauthenticated retrieval from the [official proceedings PDF](https://aclanthology.org/2025.naacl-long.164.pdf) succeeded. Retained 4,380,603 bytes, SHA256 `8419300f46a094a210288de2eb5fb1c5e4f7914fe2139a3e820ec4e22e973d65`, 23 pages, outside git at `D:/ic-data/natural-case-source-v1/2025.naacl-long.164.pdf`. Used the existing system Python 3.12.10/PyMuPDF 1.28.2; no package installation or change to the pilot environment. An initial console print hit Windows encoding after successful UTF-8 file extraction; explicit UTF-8 stdout corrected display. No source PDF was modified.

Read complete relevant PDF pages 8–9 (§6 and Table 3), 17–18 (E.1/E.2), 22–23 (Table 4, H/I), and model/dataset text on page 4. Rendered and visually inspected pages 8, 9, 17, 18, 22 and 23 to verify table/footnote/column binding. Compared with actual [preprint v1 HTML](https://arxiv.org/html/2412.05353v1), not merely abstracts. This is a targeted comparison, not a full-paper equivalence proof or new novelty survey. [arXiv history](https://arxiv.org/abs/2412.05353) lists only v1 at inspection.

## Findings

- Both versions use Table 3 for baseline binary QA and Table 4 for the appendix ablation study. Relevant QA table entries and the ablation baseline row agree across the checked versions. The README's association of §6.1 with Table 4 must not be explained as established proceedings renumbering. Do not recover unreported evaluated denominators or raw success counts from rounded percentages.
- The relevant QA operation remains zero-shot comparison of correct versus incorrect answer-token preference, with paired Yes/No questions and nominal binary chance 50%. The paper's base sentence inventory has 72 sentences, 24 per construction; these counts do not establish the exact follow-up artifact, post-tokenizer eligibility, evaluated question count or independent sampling units for a local reproduction. No local model accuracy is reported here.
- The proceedings retain the QA/continuation mechanism dissociation and warning about low-mass relative continuation reversals. The new source does not supply a common interpretation measure, verified histories or report-task validity. Hardware/whole-paper GPU cost descriptions do not estimate local CPU BF16 loader fit or throughput.
- Public branch inventory returned `main` at `3ea8380a08e6ea601cf65f1b624f74ef29fc765b`, `CR` at `70834b182249e5af4439bb009e7d627320c6a0a7`, and `gemma` at `ace03defd1c2f519cb03f83fd2e75ac60097878d`. Their `data_csv` directory is the same Git tree `53d6a6034e9ae6dedaf19be045e12e3defe170e2`, which lacks the named default file. The CR reading-comprehension source is byte-identical to main's audited source.
- The gemma branch lacks `readingcomp_evaluation.py`. Its `icl_eval.py` is pinned blob `b6cf4d63d4505891bc6cbed4e1ce6dcdd2328fc4` (also present on main), SHA256 `4caf4773eb4e39d7183afa20860e1c130a0cabe888398b40fa694b7eadac0ecc`. It defaults to a different model and root-relative data name and retains the inspected `embed_out`/skip/overall-denominator pattern. Read only; no execution or extension of the closed AST audit. It does not by itself establish the actual paper operation.
- Public release inventory and matching tag refs returned empty lists. The connector rejected its unsupported `/tags` collection endpoint; the supported matching-ref endpoint supplied the tag observation. The named missing-file history query at main returned empty. This does not exhaust private artifacts, every historical path/commit or unadvertised resources.

The pinned README's MIT declaration is a real declaration; the paper's own assertions about upstream dataset licences are provenance leads, not a fresh verification of every artifact's coverage/notices. No external source/data/PDF is incorporated into the repository distribution.

## Decision

An exact executable replication is not identifiable from this bounded public record alone. Do not substitute the available contrastive CSV or a CPU/canonical-softcapped implementation while describing it as the paper's exact execution. Preserve the absence as unresolved provenance, rather than a negative capability result. No new model launch, access request, SAE stack or change to past gates follows.

Next independent task: prepare one **explicitly declared adaptation case**, if warranted, specifying the exact available data, independent truth/shortcut audit, paired/family units, canonical versus projected operation and local resource dependencies. Its question and decision benefit must justify the added model before an access request. It may be rejected; no desired positive result is presumed. A future successful QA adaptation could only motivate fresh comprehension qualification, never bypass P4/P5.

The [small provenance manifest](results/published-qa-source-v1/provenance-followup.json) retains pins, retrieval endpoints, parser identity and limits. Original reviewed audit/source/result bytes remain unchanged. This follow-up is investigator reading, not fresh independent approval.
