# Route reassessment v2: independent design criticism

30 November 2026. Reviewer: fresh read-only Claude general-purpose subagent, used as the fallback because the owner's default Codex reviewer was out of credit until 22:30 IST. Reviewed snapshot `7ba7b41` (revision 1 of `docs/route-reassessment-v2.md`). This is criticism, not approval.

## Prompt (summary of the exact brief)

The critic worked read-only, with public web pages allowed. It was asked to check:

1. Every number in the pattern table against the cited records, and whether "the answer channel is the binding failure" is warranted or skips alternatives (interface, material, criteria).
2. Whether the literature supports the size argument, including misquotes, omitted contrary evidence, and the transfer from artificial injection to natural revision.
3. Whether stopping work on the 1.5B checkpoint is consistent with AGENTS.md, and whether a larger model is a principled route change or a forbidden ladder.
4. Whether the screen is specified well enough to freeze, and whether the cost is stated correctly.
5. Whether a cheaper decisive alternative exists.
6. Overstatement and authority.

## Response record (condensed, not verbatim)

**Verdict: do not proceed as proposed; proceed only after the listed changes.**

**Validity-critical findings:**

- **Literature misread.**
  - Hahami 2607.14111 was cited against its abstract, which says "models as small as 2B parameters introspect reliably well above chance". Untrained Llama 3B peaks at about 65% and 8B at about 88% on localization, against 20% chance. Revision 1 quoted only the averages over all settings.
  - Macar 2603.21396 was omitted. On OLMo-3.1-32B, the base model does not discriminate injected from control trials, and after DPO it reaches +9.8 TPR−FPR. On Gemma 3 27B, the base model has a 42.3% false-positive rate, while the instruct model detects 10.8% with 0% false positives.
  - Rubin's 89.6% is a layer-0, α = 4 setting chosen after the sweep; layer 6 gives 37.7%.
  - Task format, elicitation and post-training dominate size. Route B's and Route C's claims are unsupported, and the transfer from injection to natural revision is unjustified.
- **Pattern table misattributed.**
  - Lexical v2 and v3 ran on the 0.5B model.
  - The v2 answer channel scored 10/12 and 8/12 alone, and 12/12 order-averaged.
  - The routing answer channel passed calibration (31/32); the intervention failed.
  - v3 resolved decisions were 5/6 and 5/8; the readout was the worse channel.
  - Generation 0/6 is a parser artefact; likelihood answered 38/48 correctly.
- **"Most runs used raw prefixes" is false.** Lexical v2 and v3 used ChatML, and the syntax and readout runs used the native template. Only routing and referent/payload used raw prefixes.
- **The binding-answer-channel inference skips alternatives.** It ignores the strictness of the conjunctive gates (73-80% per view gives about 0/12 pairs), untested readout adequacy, the unprompted referent continuation, and the variety of failure kinds. It also reverses "no capacity-cause inference" without new evidence.

**Important findings:**

- Earlier ladder rulings are not cited or superseded.
- Calling a 1.5B retest "tuning" contradicts running the 1.5B in the same screen.
- The study-design rule about low report comprehension concerns measured comprehension, not comprehension predicted from literature.
- The screen is underspecified:
  - criteria and branches;
  - base versus instruct models;
  - the gate-3 positive is unknown for Qwen-32B, so the pipeline must be validated on Rubin's exact OLMo-3-1125-32B setting with a sham and a broken control;
  - gate-2 design;
  - material separation;
  - the Linux environment, guard and auto-termination;
  - pinned revisions, which the critic retrieved as current heads: Qwen2.5-32B-Instruct `5ede1c97…`, Olmo-3-1125-32B `c2b61dae…`, Olmo-3.1-32B-Instruct `ac0587e4…`.
- The cost is plausible, but it is not measured, omits about 130 GB of storage, and omits the downstream envelope for the whole route.

**Cheaper or better alternatives:**

- Run the full screen on the local 1.5B first, free.
- A 7-8B model is not excluded: Hahami's results, and OLMo 3 7B with training checkpoints.
- Gemma 3 27B IT is better grounded than Qwen2.5-32B (Macar).
- Set thresholds from what the report test needs.

**Minor findings:**

- The feliciachen01 denominators are conflated: pooled at most 3/7,000; the [0, 13%] interval is a held-out split; κ = 0.28 grading; 4-bit 7B.
- One extended search is thin, and it missed Macar.
- The prior-work entry states the contested size claim as fact.

## Investigator answers

All validity-critical findings are accepted. Revision 2 of the reassessment:

- corrects every table row (checkpoints, interfaces, per-channel counts, what failed);
- withdraws the "answer channel is binding" and size inferences;
- rewrites the literature section with Hahami's headline and caveats, Macar, Rubin's setting and caveats, and the feliciachen01 denominators;
- cites the three earlier ladder rulings and keeps them;
- replaces the rental proposal with a free, decision-carrying screen on the local 1.5B, with fixed branches. A larger checkpoint is considered only if that screen fails under clean conditions, ordered 7-8B, then Gemma 3 27B IT or OLMo-3.1-32B-Instruct, with OLMo-3-1125-32B base only for pipeline validation;
- defers any owner spending request until a whole-route envelope exists.

The $30 request already sent to the owner is withdrawn. The `prior-work.md` entry is corrected by an appended note, and the original stays as history. The criteria, controls, splits and environment the critic listed will be fixed in the screen protocol, which needs its own fresh review before any run.
