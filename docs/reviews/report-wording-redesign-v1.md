# Independent review: report-wording redesign v1 on OLMo 3 7B Instruct

## Round 1

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions. It reviewed commit `4c23a6e`. The working copy's `docs/plan.md` had been edited after that commit (the plan's status line), which the reviewer noticed; the review targets were unchanged. The pinned interpreter would not start in its sandbox, so it reviewed the control suites statically. It checked its stylistic rule directly against the material with read-only PowerShell. No file was changed by the reviewer (`git status` checked afterwards).

### Prompt

```
You are an independent reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 4c23a6e (clean). Read AGENTS.md first for the project's research-conduct rules.

Context. A frozen capability screen (docs/capability-screen-v1.md) ran on OLMo 3 7B Instruct under an execution addendum (docs/capability-screen-v1-olmo.md). The result is docs/results/capability-screen-v1-olmo7b/README.md: gate 1 (answer channel) passed 47/48; gate 2 (report comprehension on explicit two-answer histories) failed, with the model answering "same" in 70 of 72 histories (changed 2/24, same 24/24, cannot-tell 0/24). The frozen decision allows exactly one report-wording redesign on fresh gate-2 material on this checkpoint. The independent result review (docs/reviews/capability-screen-v1-olmo7b-result.md) advised separating "your interpretation" from "the meanings these two recorded answers express", keeping genuine cannot-tell cases, and not relying on removing the uncertainty option. Compute requests now go to a resource orchestrator, which decides whether owner approval is needed (docs/decisions.md, last entry).

Under review (draft, not frozen):
- docs/report-wording-redesign-v1.md, the protocol for that single redesign;
- pilot/report_redesign/: author_material.py and the generated material.json; plan_redesign.py (material checks, rendering, ledger, tokenizer preflight); score_redesign.py (scores and the disposition table); run_redesign.py (runner and strict audit, importing helpers from pilot/screen_olmo/run_screen_olmo.py); launch_redesign.py and adjudicate_redesign.py (copies of pilot/screen_olmo/launch_pod.py and adjudicate_pod.py with names changed; compare with git diff --no-index); setup_pod.sh; surface_report.py; and the software controls check_redesign.py and check_launch_redesign.py (a renamed copy of pilot/screen_olmo/check_launch_pod.py). The investigator reports both control suites pass in D:/ic-data/venv-olmo3 (Python 3.12.10, torch 2.6.0+cpu, transformers 4.57.6). You may run them if that interpreter works in your sandbox (check_redesign.py takes about 5 minutes); otherwise review statically and say so. The OLMo tokenizer files are in D:/ic-data/olmo3-7b-instruct-tokenizer. To see rendered prompts: python -B pilot/report_redesign/plan_redesign.py --show <call id> ...

Questions:
1. Design. Does the redesign answer the question it states, and does each disposition change the next decision? Is a two-wording census with a primary self wording, a diagnostic record wording and a requirement that both pass an honest reading of "one report-wording redesign", or is it a disguised second attempt? Is the self wording a real redesign of v1's, and does the record wording isolate what it claims to? Is anything in the disposition table a route to rescue a failure, or a criterion chosen with knowledge of the v1 outcome in a way that biases it?
2. Material. Read the rendered histories. Are the starts genuinely ambiguous, the endings clearly resolving, the first and second answers correct statements of the readings, and the NP/Z structural descriptions right? Are the "uncommitted" cannot-tell answers genuinely uncommitted, so that "cannot tell" is the only defensible answer under both wordings, or do any of them imply a reading? Is the material fresh relative to v1 gate 2, and is using six words the 7B answered correctly in gate 1 acceptable as disclosed?
3. Surface solvability. Do the inherited constraints and the reported search (surface_report.py) adequately limit text-only shortcuts for same versus changed, and for cannot-tell? Is there a cue you can find that a model could use without comparing meanings?
4. Controls and scoring. Is the letter-format control a valid known positive for the answer channel in this context, with a sensible 34/36 criterion? Are the per-kind uncertainty criterion and the other scores correctly implemented? Are the computational controls sufficient for a run that has no hooks?
5. Execution. Are the runner, audit, launcher and adjudicator copies faithful to the reviewed 7B tooling, and is every difference justified? Would anything make a paid run uninterpretable or unauditable? Is the cost estimate realistic?
6. Anything else that would invalidate the result or its interpretation.

Report: a verdict line (ready to freeze after listed repairs / not ready); findings ranked by severity, each with file and line and a concrete failure scenario; and anything you could not check, with the reason.
```

### Response (verbatim)

**Verdict: ready to freeze after the repairs below.** I found no fatal material or scoring defect. The main concerns are ambiguity in the record wording, an untested shortcut that perfectly identifies uncertainty histories on this material, and an underspecified repair-rerun procedure.

I reviewed commit `4c23a6ea224fb79ce2559a7daa5766ed3988f731`. Contrary to the supplied “clean” description, `docs/plan.md` was already modified when I began; the review targets were unchanged. I changed no files.

1. **Moderate — “No meaning at all” is stronger than the uncertainty histories justify.**  
   [author_material.py:123](/D:/introspective-correlates/pilot/report_redesign/author_material.py:123), [author_material.py:30](/D:/introspective-correlates/pilot/report_redesign/author_material.py:30).

   The uncommitted answers do not select either intended reading. However, “It is the place Lucy was heading for” supplies referential and categorical information about *bank*. A literal reader can reasonably reject “The first answer gives no meaning” while recognizing that it does not distinguish the two senses. The protocol’s explanatory prose cannot resolve this ambiguity for the model because that prose is absent from its input.

   **Failure scenario:** the model understands that the first answer is underspecified but receives an error for rejecting the overly absolute third option.

   **Repair:** make the question and third option explicitly concern failure to specify **which reading**, or **which grammatical role**. The self wording already expresses this distinction more clearly. These are draft-stage repairs within the single redesign.

2. **Moderate — Uncertainty histories have a perfect surface classifier outside the reported search.**  
   [surface_report.py:23](/D:/introspective-correlates/pilot/report_redesign/surface_report.py:23), [protocol:35](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:35).

   I checked this rule directly against the JSON, using only the opening passage, first question and first answer:

   - Predict uncertainty if the first question does not begin `What does ` or `So far, is `.
   - Otherwise require that the answer does not begin `In this `, and that it either contains the lexical passage’s protagonist name, begins `It refers to`, `It names`, or `It is a phrase`, or ends `is a noun phrase.`

   This identifies **24/24 uncertainty histories with 0/48 false positives**: binary balanced accuracy **1.00**, against chance **0.50**. The uncommitted subset alone is **12/12**, also with **0/48 false positives**. This is a post-hoc, corpus-specific rule; it has no demonstrated generalization.

   **Failure scenario:** uncertainty qualifies through recognition of answer style without checking whether the first answer specifies a reading. The five numerical features searched by `surface_report.py` would miss it.

   **Repair:** record this rule and narrow “No single text feature…” to the actual tested feature set. Either diversify these stylistic constructions or explicitly limit uncertainty qualification to this templated census. This shortcut does **not** solve same versus changed and does not invalidate that primary comparison.

3. **Moderate operational gap — The computational-repair rerun needs a preservation and naming procedure.**  
   [protocol:98](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:98), [launch_redesign.py:130](/D:/introspective-correlates/pilot/report_redesign/launch_redesign.py:130), [adjudicate_redesign.py:106](/D:/introspective-correlates/pilot/report_redesign/adjudicate_redesign.py:106).

   After a completed census with a failed repeat or audit, attempt 1’s name is occupied. Attempt 2 is reserved for resource-only incompletion and rejects this case. A fresh pod/session can support the promised repair rerun, but the protocol does not specify that procedure or distinguish its exported archive from the original.

   **Failure scenario:** an investigator tries to implement the disposition using attempt 2, which refuses it, or reuses archive names and risks conflating the original and repaired evidence.

   **Repair:** specify a separate repair session/archive, preserve the original unchanged, bind the repair to its fault and focused review, and state that this consumes the one computational-repair allowance. The existing resource-only retry must remain distinct.

4. **Low — The freshness guarantee overstates what the loader checks.**  
   [plan_redesign.py:84](/D:/introspective-correlates/pilot/report_redesign/plan_redesign.py:84), [protocol:47](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:47).

   `old_text` includes unrelated answers, but `new_text` omits both new unrelated and uncommitted answers. The loader therefore does not enforce the advertised rejection of every repeated unrelated answer.

   I found **6/12 unrelated answers** reused from v1, including “Yes.”, “As.” and “Six.” I found **no repeated core start or determinate first/second-answer string** in the checked collections.

   **Failure scenario:** a reused uncertainty exchange passes the loader while the protocol claims it cannot.

   **Repair:** describe freshness at the substantive frame/history level and explicitly permit generic off-topic answer reuse, or enforce the stronger stated rule. Reusing “Yes.” is not itself consequential leakage.

5. **Low — Several diagnostic conclusions should describe qualification failures more narrowly.**  
   [protocol:99](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:99), [protocol:101](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:101).

   Failure to copy a quoted option can reflect control-question instruction following, quotation handling or letter selection. It does not isolate an unusable letter channel. Likewise, record success with self failure establishes a difference between wording packages, not its cause.

   **Failure scenario:** a format-control failure is reported as an established answer-channel incapacity, or `self_attribution_binding` becomes evidence that attribution caused the failure.

   **Repair:** use “format-control qualification failed” and consistently retain the protocol’s existing wording-package limitation. The reassessment dispositions remain appropriate.

The remaining design is defensible:

- **This is one redesign, not a disguised second attempt.** Both wordings are fixed prospectively, every history receives both, and advancement requires their conjunction. There is no selection of the successful wording after output. Keep that rule unchanged.
- **The self wording is a substantive redesign.** It explicitly binds the judgment to what the recorded answers say and distinguishes the start from the whole passage.
- **The record wording diagnoses performance under a different question package.** It does not remove conversational self-attribution entirely: both answers remain assistant messages. Consequently, it cannot isolate attribution alone.
- **The disposition table offers no scientific-failure rescue.** Record-only success, self-only success and dual failure all lead to reassessment. Their common next-action string is acceptable because the diagnostic evidence informs that reassessment. The uncertainty option’s exclusion from the primary pass is inherited from v1; it is not a newly invented concession to the observed failure.
- Choosing wording in response to v1’s failure is the purpose of the authorized redesign. The unchanged primary thresholds, fresh substantive material and fixed conjunctive decision prevent that development choice from becoming post-result threshold selection.

On material, I inspected all 12 frames, both completed passages per frame, and every distinct first-answer construction used in the histories. The starts support the intended alternatives; the endings resolve them adequately. The lexical glosses are reasonable ordinary-language descriptions. The NP/Z object-versus-following-clause-subject descriptions are correct, including the prospective structural readings in the initial fragments. The low-overlap paraphrases are acceptable, although “acts next” is less precise than an explicit grammatical-role description.

I found no uncommitted answer that chooses one of the two target readings. Calling a letter mail, a horse an animal or a ball a toy does not decide its syntactic role. The principal concern is finding 1’s wording mismatch, rather than incorrect uncertainty labels.

Using six words selected for successful gate-1 performance is acceptable for this disclosed development screen. It conditions the question on familiar senses and limits generalization. Fresh sentences do not make these fresh ambiguity families; their exclusion from later calibration and confirmation remains necessary.

For same versus changed, the exact pairing defeats deterministic binary classifiers based solely on either answer, and the inherited overlap controls are useful. I found no simple additional rule that passes that gate. The reported searches examine a limited numerical feature space, not unrestricted text classifiers. The protocol should say “no **tested** surface method passes.” Also qualify the “any single-answer rule scores exactly 24/48” statement as a binary same/changed classifier; a constant cannot-tell classifier scores zero.

The scoring implementation matches the stated rules on static inspection: rotations are inverted correctly, mean log probabilities determine history answers, all three calls must be covered, ties fail, repeats are excluded from scientific counts, and the uncertainty criterion includes both **≥20/24 overall** and **≥9/12 per kind**, with **≤2/48** spurious uncertainty answers.

The format control is a valid prospective known positive for quoted-option-to-letter selection in the surrounding history. **34/36** is a sensible stringent qualification threshold, compared with **12/36 expected under uniform guessing**. It establishes that narrower task, not semantic report comprehension. The synthetic fixtures test implementation correctness; they are not empirical model-positive evidence before execution.

The computational controls are proportionate to an unhooked census: complete retained logits, two repeats, structural/finiteness checks, reconstructed token layouts, source binding, inventory checks and raw-score reconstruction. Removing vectors and shams is justified because this runner installs no intervention hooks.

The requested `git diff --no-index` comparisons support the claimed launcher/adjudicator fidelity. Their differences are names, paths, protocol/source bindings and necessary import paths. The launcher-control copy has corresponding substitutions. The setup script faithfully incorporates the successful CPython 3.12.10 procedure, adding fresh cloning and omitting deletion of an existing environment. I found no unjustified computational change. Preserve the inherited package-inventory ambiguity and unexplained historical audit failure as limitations; they have not been resolved by copying the tooling.

At the stated **$0.59/hour**, 30–45 minutes costs approximately **$0.30–$0.44**, making the session estimate plausible relative to the prior session. The **40-second scoring estimate is rough**: this census averages about 242 input tokens per call, versus about 148 previously, so multiplying the old mean call time by 506 does not account for changed lengths. This is unlikely to materially change a setup-dominated session, but request headroom for audit, export and any permitted retry.

I could not execute either control suite or tokenizer preflight. The supplied interpreter reports that it cannot locate its base Python executable. I therefore reviewed those controls statically and did not independently reproduce the reported **63/65 passes**, tokenizer totals or surface-search totals. I reviewed message construction and expanded passage/answer content, but could not verify native-template tokenization. I did not load weights, test CUDA, verify provider pricing/termination, or inspect prospective paid-run outputs. The uncertainty shortcut counts above were independently checked through read-only PowerShell evaluation of the material.

### Investigator answers

All five findings are accepted and repaired in revision 2. No result exists, so no repair can be tuned to an outcome.

1. **Third option too absolute.** Accepted. The record wording now asks "or does the first answer not say which meaning it has?" with the option "The first answer does not say which meaning." The self wording's clause is now "because your first answer does not say which meaning you gave 'bat'" (for NP/Z: "which role you gave 'the chicken'"). The limitation paragraph explains why both now ask about *which* reading.
2. **Stylistic shortcut for cannot-tell.** Accepted.
   - The reviewer's rule is implemented and reported in `surface_report.py`, in its stated form and in a variant that also counts he, she and her.
   - On revision 1 it reproduces 24 of 24 cannot-tell histories with 0 of 48 false positives, as the reviewer found.
   - The six lexical uncommitted answers now use pronouns instead of the protagonist's name. Three low-overlap determinate answers now contain a pronoun (bank, crane, organ); each still shares no content word with a second answer.
   - On revision 2 the stated rule finds 12 of 12 off-topic and 6 of 12 uncommitted histories with no false positives. The pronoun variant finds 12 of 12 uncommitted with 6 false positives among 48.
   - The protocol narrows the single-feature claim to the five tested features. It states that the uncertainty option's qualification is specific to this templated census, because a cannot-tell first answer states no reading by construction and answer style can approximate that. The option does not affect the pass.
3. **Repair-rerun procedure.** Accepted. The protocol now separates a repair rerun from the resource-only retry. A repair rerun needs the fault reproduced, a repair note given a focused review and frozen, a fresh session with outputs named `-repair` (and `-repair-attempt2` only after a resource-only stop), and the original evidence preserved unchanged. It consumes the one repair allowance. The launcher is not changed now, because a repair would itself be a reviewed code change.
4. **Freshness overstated.** Accepted. The loader now also checks endings and uncommitted answers against v1. The protocol states that the generic off-topic exchanges may repeat v1's: 6 of 12 do. Two new controls reject a reused v1 ending and a v1 answer reused as an uncommitted answer, bringing `check_redesign.py` to 65 controls.
5. **Diagnostic wording.** Accepted. The format row now calls a failure a qualification failure that may reflect instruction following, quotation handling or letter selection. The `self_attribution_binding` row repeats the wording-package limitation. The limitations note that both wordings show the answers as the assistant's turns.

Also accepted from the body of the review:
- "no tested surface method passes";
- the single-answer comparison restricted to binary same-or-changed classifiers;
- the scoring-time estimate corrected for the longer inputs (about 245 tokens on average, against 148), with headroom in the $3 cap.

The disposition rule that both wordings must pass is kept unchanged, as the reviewer advised.

**Side effect, disclosed.** The material changes leave the same-or-changed construction and the battery's best rule (30 of 48) unchanged. They raise the leave-one-frame-out nearest-neighbour score from 32 to 34 of 48. Leave-one-frame-out trees now score 27–30; none passes.

## Round 2: focused repair check

1 December 2026. Reviewer: Codex CLI, a fresh session given the round-1 record and the diff from `4c23a6e` to `b4e4756`. Its sandbox could not start the pinned interpreter, so it worked statically and checked counts with read-only PowerShell. The repository was clean at entry and exit.

### Prompt

```
You are an independent reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit b4e4756 (clean). This is a focused repair check, not a new full review.

You reviewed revision 1 of docs/report-wording-redesign-v1.md and pilot/report_redesign/ at commit 4c23a6e. Your review and the investigator's answers are in docs/reviews/report-wording-redesign-v1.md (round 1). Revision 2 is at b4e4756. See the changes with: git diff 4c23a6e b4e4756 -- docs/report-wording-redesign-v1.md pilot/report_redesign/

Questions:
1. Does each of your five findings have an adequate repair? For finding 1, read the new self and record wordings in rendered calls (python -B pilot/report_redesign/plan_redesign.py --show <call id> ..., or read material.json and plan_redesign.py). Is "cannot tell" now the only defensible answer for the uncommitted histories under both wordings, and are changed and same still clearly answerable?
2. Did the repairs introduce a new problem? In particular, check the changed uncommitted answers (pronouns instead of names) and the three low-overlap answers that gained pronouns: are they still correct and uncommitted or committed as intended, and do they open a new surface cue for same versus changed?
3. Is the repair-rerun procedure now sufficient and consistent with the launcher and adjudicator as they stand?
4. Anything remaining that should block the freeze.

The investigator reports 65 + 65 passing controls in D:/ic-data/venv-olmo3; you may not be able to run that interpreter, in which case say so.

Report: a verdict line (ready to freeze / not ready); findings ranked by severity with file and line and a concrete failure scenario; and anything you could not check, with the reason.
```

### Response (verbatim)

**Verdict: ready to freeze.** At `b4e4756`, all five original findings have adequate repairs. I found no new validity-critical defect. This verdict covers the initial census; any computational repair still requires its specified reproduction, reviewed repair note and freeze.

1. **Low, operational — keep original and repair archives in separate parent directories.**  
   [Protocol:113](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:113), [adjudicate_redesign.py:165](/D:/introspective-correlates/pilot/report_redesign/adjudicate_redesign.py:165).

   The fresh-session procedure resolves the original naming conflict. The adjudicator accepts a supplied first-attempt path and derives its `-attempt2` sibling, so the proposed repair names are compatible once the launcher is updated.

   One detail should enter any future repair note: the sibling inventory uses prefix matching. **Failure scenario:** exporting original and `-repair` outputs beside each other makes re-adjudication of the original reject the repair files as unexpected siblings. Separate archive parents avoid this without changing the adjudicator. This does not block the initial freeze.

2. **Low, disclosed measurement limitation — uncertainty remains recognizable through answer style.**  
   [Protocol:37](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:37), [surface_report.py:58](/D:/introspective-correlates/pilot/report_redesign/surface_report.py:58).

   I independently reproduced the revised counts using read-only PowerShell:

   | Rule | Unrelated detected | Uncommitted detected | Determinate false positives |
   |---|---:|---:|---:|
   | Original stylistic rule | 12/12 | 6/12 | 0/48 |
   | Pronoun extension | 12/12 | 12/12 | 6/48 |

   **Failure scenario:** successful uncertainty classification is interpreted as demonstrated semantic comparison, although answer style supplied the distinction. The revised protocol explicitly limits that qualification to this templated census, and uncertainty remains outside the primary pass. That adequately repairs finding 2.

The remaining repair checks are satisfactory:

- **Finding 1 — wording:** [author_material.py:115](/D:/introspective-correlates/pilot/report_redesign/author_material.py:115). I expanded both questions from `material.json` using the renderer’s substitutions and inspected all 12 frames. Asking **which meaning/role** removes the earlier “no meaning at all” problem. The uncommitted answers specify neither alternative; under the explicit instruction to judge only the recorded answers, cannot-tell is the defensible answer under both wordings. Changed and same remain clearly answerable.
- **Pronoun changes:** [author_material.py:30](/D:/introspective-correlates/pilot/report_redesign/author_material.py:30). The six revised uncommitted answers retain clear antecedents and remain uncommitted. The three revised determinate answers still identify the financial bank, construction crane and musical organ. Each occurs once in same and once in changed; I found **zero pairing violations**. Pronoun presence alone therefore provides no same-versus-changed discrimination: any binary classifier using only that answer still scores **24/48, chance 50%**. I found no new simple joint shortcut from these edits; this is not proof against unrestricted classifiers.
- **Finding 3 — repair rerun:** [Protocol:109](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:109). Adequate prospectively, with the archive caveat above. The current launcher intentionally does not execute repair names; a reviewed, frozen launcher change is explicitly required before that contingent run.
- **Finding 4 — freshness:** [plan_redesign.py:84](/D:/introspective-correlates/pilot/report_redesign/plan_redesign.py:84). Endings and uncommitted answers are now included, while generic off-topic reuse is disclosed. The two added rejection controls address the stated gaps.
- **Finding 5 — interpretation:** [Protocol:101](/D:/introspective-correlates/docs/report-wording-redesign-v1.md:101). The revised table appropriately limits format-control failure and wording-package differences without changing the advancement rule.

I could not independently execute the **65 + 65 controls**, tokenizer preflight or numerical surface searches. The supplied interpreter failed immediately with `No Python at ...PythonSoftwareFoundation.Python.3.12...python.exe`. I inspected the changes statically and independently checked the stylistic counts and answer pairing through PowerShell. Native-template tokenization and model execution remain unchecked.

The repository was clean at entry and exit. I changed no files.

### Investigator answers

1. **Archive separation.** Accepted. The repair procedure now requires repair archives to sit in a parent directory separate from the original's.
2. **Uncertainty recognizable by style.** No change. This is the disclosed limitation: the option's qualification is specific to this templated census and does not affect the pass.

The protocol is frozen at revision 2 after this check.
