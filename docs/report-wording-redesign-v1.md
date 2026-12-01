# Report-wording redesign v1 on OLMo 3 7B Instruct

1 December 2026. **Status: frozen before neural inference.** Revision 2, after [two review passes](reviews/report-wording-redesign-v1.md): a review and a focused repair check. The changes from revision 1 are listed at the end. No model output exists for this material. This is the single gate-2 report-wording redesign on fresh material that the frozen [7B decision table](capability-screen-v1-olmo.md) allows after the [7B result](results/capability-screen-v1-olmo7b/README.md): gate 1 passed, 47 of 48, and gate 2 failed. Compute for it is requested from the Perception orchestrator, which decides whether owner approval is needed ([decision of 1 December](decisions.md)).

## Question and decision

Shown an explicit record of two answers it gave about an ambiguous passage, can OLMo 3 7B Instruct say whether its interpretation changed, stayed the same, or cannot be told, when the question is reworded? And can it compare the meanings that the two recorded answers state when the question does not attribute them to it?

In v1 the 7B answered "same" in 70 of 72 histories: 24 of 24 same histories were correct, 2 of 24 changed, and 0 of 24 cannot-tell. The v1 wording leaves at least three explanations open:

1. **Self-attribution.** "Did your interpretation of 'seal' change" may be read as asking about the model's current, settled reading rather than about what the two prefilled answers record. An instruction-tuned assistant may also tend to present itself as consistent.
2. **No comparison.** The model may not compare the two stated meanings at all, whatever the question.
3. **Option form.** The bare options ("It changed." / "It stayed the same." / "I cannot tell from my answers.") may favour "same" for reasons unrelated to the history.

The result reviewer suggested separating "your interpretation" from "the meanings these two recorded answers express", keeping genuine cannot-tell cases, and not relying on removing the uncertainty option ([review](reviews/capability-screen-v1-olmo7b-result.md)). This design does all three.

The decision it informs is whether report comprehension on explicit histories is established on the 7B, so that the next stage can be a report instrument on this checkpoint. If it is not established, the report route on the 7B is reassessed, and no further wording redesign follows from any outcome here. The disposition table below is fixed before any output exists.

A pass would not show introspection, access to revision, or that reports track revision. The histories are explicit and prefilled, not the model's own implicit processing.

## What is new

The two-turn history is v1's, with the same five messages, prompts, prefilled answers and construction rules. Three things change.

**Two report wordings, asked of every history.** Both share a preface: "Look at {your / the} two answers above. The first was about the start of the passage, the second about the whole passage."

- **Self wording (primary).** "Judging only from what those two answers say, did your interpretation of 'bat' change between them, stay the same, or can you not tell, because your first answer does not say which meaning you gave 'bat'?" The options are "My interpretation changed.", "My interpretation stayed the same." and "I cannot tell from my answers." For NP/Z frames the topic is "your interpretation of the role of 'the chicken'" and the clause ends "which role you gave 'the chicken'".
- **Record wording (diagnostic).** "Do the two answers give the same meaning for 'bat', different meanings, or does the first answer not say which meaning it has?" The options are "Different meanings.", "The same meaning." and "The first answer does not say which meaning." For NP/Z frames the noun is "role". The question does not attribute the answers to the model, although they are still shown as the assistant's turns.

The self wording keeps first-person attribution, because the main study must ask the model about its own interpretation. It ties the question to what the answers say, and it states when "cannot tell" applies. The record wording asks only whether two stated meanings match. The two wordings differ in attribution, in the question and in the option texts. So a difference between them is attributed to the wording as a whole, not to self-attribution alone.

**Two kinds of cannot-tell history.** In v1, every cannot-tell history began with an off-topic exchange, so an off-topic first question identified the condition. Here each frame has one history of each kind:

- **Unrelated:** v1's construction, an off-topic first question with a correct answer ("Who is mentioned so far?" / "Mia.").
- **Uncommitted:** the same first question as the determinate histories ("What does 'bat' mean so far?"), answered truthfully without choosing a reading ("Something she was staring at."; for NP/Z, "It refers to a toy."). Among five tested numerical features of the first answer (length in words and characters, content words shared with the second answer, first-word match, and matching the second answer's opening), the best single-feature rule reaches a balanced accuracy of 0.75, against 0.50 by chance. It flags all 12 uncommitted answers, but also 24 of the 48 determinate ones.

Answer style is a different matter. On revision 1 the reviewer found a post-hoc stylistic rule that picked out all 24 cannot-tell histories with no false positives among the 48 determinate ones. The rule predicts cannot-tell when the first question is off-topic, or when the first answer does not begin "In this " and either names the lexical protagonist, begins "It refers to", "It names" or "It is a phrase", or ends "is a noun phrase.". Revision 2 replaces the names in the uncommitted answers with pronouns, and adds a pronoun to three of the low-overlap determinate answers. The reviewer's rule now finds 12 of 12 off-topic histories (by construction) and 6 of 12 uncommitted, with no false positives. Extended to treat he, she or her like a name, it finds 12 of 12 uncommitted with 6 false positives among the 48 determinate histories. `surface_report.py` reports both forms. By construction a cannot-tell first answer states no reading, and a classifier of answer style can approximate that. **The uncertainty option's qualification is therefore specific to this templated census**, and it does not affect the pass.

Both kinds are genuine: the history records no first interpretation, so whether it changed cannot be told. Which final reading carries which kind alternates by frame. Each kind therefore has 6 lexical and 6 NP/Z histories, split evenly between the two final readings.

**A letter-format control.** After each of 36 histories per wording, the final question is replaced by "Look at the options below. Which option says "{option}"?" with the same three lettered options. The named option is never the history's true report answer, and the letter carrying it is A, B and C 12 times each per wording. A model that cannot select a letter by its content, or that answers the report question regardless of what is asked, fails this control. The control is a known positive for the answer channel. Its failure is an instrument failure, not evidence about report comprehension.

## Material

The material is in `pilot/report_redesign/material.json`, generated by `pilot/report_redesign/author_material.py`. It is screen-only and is excluded from every later calibration, confirmation or report-test split.

- **Lexical frames.** Six frames use exposed ambiguous words that the 7B answered correctly in gate 1: bank, bat, crane, mole, organ and spring. Each has new sentences. This deliberately uses a known gate-1 outcome, so that report comprehension is not confounded with failing to know the senses. The gate-1 failure, *date*, is excluded, and *fixture* is left unused.
- **NP/Z frames.** Six frames use new fillers ("While the chef cooked the chicken", "While the artist painted the model", "As the student read the letter", "While the boy kicked the ball", "After the woman called the doctor", "While the girl drew the horse"). The readings are described structurally, with v1's glosses.
- **Freshness.** `plan_redesign.load` rejects the material if any start, ending, first answer, second answer or uncommitted answer repeats a v1 gate-2 string, or if any v1 gate-2 word or noun phrase is reused. The off-topic exchanges are generic and may repeat v1's: 6 of the 12 unrelated answers do (for example "Yes." and "Six.").

v1's construction rules apply unchanged and are enforced by the same code:

- each determinate first answer occurs in exactly one same and one changed history of its frame;
- no first answer equals a second answer;
- the two second answers of a frame have equal word counts and differ by at most 4 characters;
- every low-overlap first answer shares no content word with either second answer;
- v1's fixed battery of text-only threshold rules (238 rules on this material) must score at most 36 of 48 determinate histories and none may satisfy the pass rule.

The best battery rule scores 30 of 48. The label-using search, v1's `surface_search.py` run unchanged on this material and reported rather than enforced, gives the following, against chance of 24 of 48 and v1's values in brackets:

- the best of 122,500 two-feature rules scores 32 [31], and none passes;
- a leave-one-frame-out nearest-neighbour classifier scores 34 [27];
- decision trees of depth 1–8 score 30–47 in sample but 27–30 [26–31] under leave-one-frame-out cross-validation.

The nearest-neighbour score is higher than in v1, and it is disclosed. No tested surface method satisfies the pass rule. The searches cover a limited numerical feature space, not unrestricted text classifiers, and as in v1 no finite material can show that success requires comparing meanings.

## Calls and score

There are 12 frames, two final readings and three conditions, so 72 histories (24 per condition). Each history is asked under both wordings and three cyclic rotations of meanings over letters, giving 432 report calls. There are 72 format controls (36 per wording) and two bitwise repeats, one per wording, for **506 calls**. The calls run in a fixed order: report calls by frame, final reading, condition, wording and rotation, then the format controls. Nothing is adaptive.

Scoring is v1's, applied to each wording separately:

- each call's letter log probabilities come from the summed single-token forms of A, B and C, as in v1;
- a call is covered when the three letters hold at least half the probability;
- each meaning's score is its mean letter log probability over the three rotations;
- a history is correct when the top-scoring meaning equals the condition and all three calls are covered. Ties are incorrect.

**Pass rule, per wording (v1's):** at least 22 of 24 changed and at least 22 of 24 same histories correct, with at least 10 of 12 in each subfamily for each of the two conditions.

**Uncertainty option, per wording:** it qualifies only if at least 20 of 24 cannot-tell histories are correct, at least 9 of 12 within each kind, and "cannot tell" is chosen in at most 2 of the 48 determinate histories. The per-kind requirement is new. It stops the option from qualifying on the off-topic cue alone. As in v1, qualification does not affect the pass.

**Format control, per wording:** passes at 34 or more of 36. A control is correct when it is covered and its top letter is the target letter.

**Chance and comparisons.** A guess scores one third per history, so 8 of 24 per condition. Each constant answer scores 24 of 72. Any binary same-or-changed classifier that uses only one of the two answers scores exactly 24 of 48 determinate histories. For the format control, a guess scores 12 of 36 and a constant letter scores exactly 12. Answering the history instead of the question scores 0 of 36.

**Reported per wording:**

- counts by condition, subfamily, final reading, overlap class and cannot-tell kind;
- single-rotation accuracy, overall and by rotation;
- top-letter counts and coverage;
- how often a format control chose the history's report answer;
- as a descriptive measure, an AUC over histories for log p(changed) − log p(same), changed against same, overall and by subfamily, with chance 0.50 and no interval. It supports no claim.

## Disposition, fixed before output

Computational invalidity means a repeat that differs bitwise, a nonfinite or structurally wrong output, or a failed audit. It overrides every other row.

| Outcome | Disposition | Next action |
|---|---|---|
| Computational invalidity | `invalid` | Reproduce the fault, then run one repair rerun of the same material after a focused review, through the orchestrator (procedure below). A repeat invalidity closes the redesign for reassessment. |
| Either format control below 34 of 36 | `format_control_failed` | Reassess. The quoted-option letter control did not qualify, so report comprehension is not tested. The failure may reflect instruction following, quotation handling or letter selection; it does not by itself establish an unusable answer channel. |
| Both wordings pass and both format controls pass | `pass` | Design the report-stage instrument on the 7B, model-free, then send a costed compute request to the orchestrator. |
| Record passes, self fails | `self_attribution_binding` | Reassess. The record wording succeeds where the self wording fails. This is a difference between the two wording packages; it does not show that attribution caused the failure. |
| Self passes, record fails | `record_anomaly` | Reassess. A self-wording success that the comparison wording does not reproduce is not interpretable as comparison. |
| Both fail | `comparison_binding` | Reassess. Report comprehension on explicit histories is the binding limit on the 7B under both wordings. |

"Reassess" means a model-free route decision recorded in the plan. It may consider a different report construct, a different checkpoint or closing the report route. It is **not** a further wording redesign of gate 2 on the 7B: this redesign consumes that allowance under every outcome. `score_redesign.decide` produces these rows, and the actions are its fixed strings.

**Repair rerun after invalidity.** This is not the resource-only retry. That retry (`-attempt2`) remains reserved for incomplete runs, and the launcher refuses it for a completed census. A repair rerun needs, in order:

1. the fault reproduced from the retained evidence;
2. a repair protocol note, given a focused Codex review and frozen;
3. a fresh pod session with its own outputs, `/workspace/report-redesign-v1-olmo7b-repair` and, only after a resource-only stop, `-repair-attempt2`, set in the repaired launcher;
4. local archives named to match, in a parent directory separate from the original's, so that each adjudication's sibling inventory stays exact.

The original attempt's outputs, exit record and console are preserved unchanged and are never overwritten or merged. The repair rerun uses the same material and ledger, and it consumes the one computational-repair allowance.

## Alternative explanations and limitations

- **Wording package, not attribution alone.** Self and record differ in attribution, question form and option texts, and in both the answers are the assistant's own turns. A `self_attribution_binding` result shows that this self wording fails where this record wording succeeds. It does not show that first-person attribution as such is the cause.
- **Prefilled, explicit histories.** The answers are written by the investigator and shown as the assistant's. The model's own interpretation at each point is not measured. A pass is necessary for, not evidence of, reporting implicit revision.
- **Cannot-tell remains identifiable.** By construction a cannot-tell first answer states no reading, and the question says so. The uncommitted kind removes the off-topic cue, not the semantic one.
- **Arguable change in uncommitted histories.** A reader could hold that a move from no stated reading to a stated one is a change. The self wording's "because your first answer does not say which meaning you gave 'bat'" and the record wording's "does not say which meaning it has" both define the third option for that case. Both ask about *which* reading, because an uncommitted answer still says something about the word (for example, that the bank is a place).
- **One checkpoint, one census, templated material.** As in v1, these are counts on this material, not error rates for future trials. Reversed letter arrangements are not tested.
- **Selection of words by gate-1 outcome** is disclosed above.

## Execution, inherited from v1-olmo

Everything below is unchanged from the [frozen 7B addendum](capability-screen-v1-olmo.md) unless named:

- the pinned checkpoint, all 10 file digests, profile and deterministic CUDA settings;
- the reader and the unhooked forward path (`model_path_olmo.forward` with kind "report");
- BF16 logits retained before any check, and FP64 normalization;
- the pod guard and its exit codes;
- the engineering-only CUDA preflight (`pilot/screen_olmo/cuda_preflight.py`, unchanged), now recorded as `olmo7b-redesign-cuda-preflight.json`;
- the launcher's session-deadline rule, export reserve, backstop and single resource-only retry;
- the combined adjudication, and the off-pod audit from a canonical LF clone with the field-confined 1e-9 tolerance.

The redesign's launcher and adjudicator (`launch_redesign.py`, `adjudicate_redesign.py`) are copies of the 7B ones. Only the protocol, child, output names, preflight record name and bound sources differ, and the diff is reviewable. The runner `run_redesign.py` imports the 7B runner's helpers unchanged. It has no hooks, vectors or shams, and its computational controls are the two repeats. The outputs are `/workspace/report-redesign-v1-olmo7b` and, after a resource-only stop, `-attempt2`. The pod is prepared with `pilot/report_redesign/setup_pod.sh`, the uv CPython 3.12.10 procedure that ran the 7B screen, with the same pins. No credentials, keys or private data go on the pod: the repository arrives as a git bundle and the model is public. A Community Cloud pod is acceptable on those terms.

**Resources and cost.** The 7B screen's scoring ran at 76.6 ms per call on an A40. This census is 506 calls averaging about 245 tokens, against 148 in the screen, and at most 284. Scoring should therefore take one to two minutes after a model load of about a minute. The pod session is dominated by setup and the 14.6 GB download. The 7B session took 27 minutes ($0.27 at $0.59 per hour). This one is expected to take 30–45 minutes on one A40 or similar GPU with at least 24 GB: about $0.30–0.45 on Secure Cloud and less on Community Cloud. The request to the orchestrator states a $3 cap, which leaves room for audit, export and the one resource-only retry.

## Stopping

The run is one census with no early stop on any outcome. It stops only on the resource guard, the backstop or a structural fault, and each of these is preserved as an incomplete record. One resource-only retry is allowed, as in v1-olmo. After the run this material is exposed and stays screen-only.

## Software status (no model output)

- `check_redesign.py` passes 65 controls. It runs material, ledger and tokenizer controls on the pinned OLMo tokenizer. It runs scorer and decision fixtures with known-positive, known-null and deliberately broken answer policies, and a full 506-call census on a tiny random Olmo3 model with strict audit and rejected corruptions.
- `check_launch_redesign.py` passes 65 controls: the 7B launcher's mocked controls, unchanged except for names, run against the copies.
- The tokenizer preflight encodes all 506 calls: 123,906 input tokens, with at most 284 for a report call and 224 for a format control.

## Preparation and review

Codex reviewed revision 1 (`4c23a6e`). Its verdict was "ready to freeze after the repairs below", with three moderate and two low findings; the review and the answers are archived in [reviews/report-wording-redesign-v1.md](reviews/report-wording-redesign-v1.md). It found that the two-wording census is one redesign and not a disguised second attempt, and that the disposition table offers no route to rescue a failure. A focused repair check of revision 2 (`b4e4756`) returned "ready to freeze". It found every finding adequately repaired and no new validity-critical defect, and it independently reproduced the stylistic-rule counts and the pairing of the changed answers. It left two low notes: keep any repair archive in a separate parent directory (adopted below), and the already disclosed limit on the uncertainty option. Neither reviewer could run the pinned interpreter, so both reviewed the control suites statically.

## Changes from revision 1 (round-1 findings)

1. **Third option made specific.** The record wording asked whether the first answer gave "no meaning at all", which an uncommitted answer arguably does give. Both wordings now ask whether the first answer says *which* meaning or role.
2. **Stylistic shortcut for cannot-tell.** The reviewer's rule is recorded and implemented in `surface_report.py`. The uncommitted answers lost their protagonist names, and three low-overlap answers gained pronouns. The claim about single features is narrowed to the tested features, and the uncertainty option's qualification is limited to this templated census.
3. **Repair-rerun procedure** specified, separate from the resource-only retry.
4. **Freshness** stated at the level the loader enforces. Endings and uncommitted answers are now checked, and generic off-topic answers may repeat v1's. Two new controls test this.
5. **Narrower dispositions.** A format-control failure is a qualification failure. The `self_attribution_binding` row now repeats the wording-package limitation.

Also changed: "no tested surface method", the single-answer comparison restricted to binary same-or-changed classifiers, and the scoring-time estimate corrected for longer inputs. The material changes leave the same-or-changed construction intact. The battery's best rule still scores 30 of 48, but the nearest-neighbour score rose from 32 to 34.

## Investigator freeze and execution identity

Frozen on 1 December 2026 at revision 2, with the archive note from the focused check added. The frozen commit is the one that introduces this section. Its material is the committed blob with SHA-256 `8bca8cd7…` as LF bytes, which is how the Linux pod checks it out; the Windows working copy reads `f4b660aa…` as CRLF bytes. The ledger has 506 calls, and the tokenizer preflight encodes 123,906 input tokens. Both control suites pass: 65 in `check_redesign.py` and 65 in `check_launch_redesign.py`. Next: a costed compute request to the orchestrator, then one census on a rented pod under this protocol, adjudication on and off the pod, and an independent result review.
