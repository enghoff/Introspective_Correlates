# Sprint Phase 2 addendum v3: masked natural histories

4 December 2026. **Status: draft, revision 1.** No masked history has been read on the 32B. This addendum amends the [Phase 2 addendum v2](sprint-phase2-v2.md), frozen at revision 2 (22a5454), after [attempt 2](results/sprint-phase2-v2/README.md) failed its exploration gate. It implements option D of the [route reassessment](sprint-route-reassessment-v1.md) (revision 2), the route's second and last redesign. Everything in v2, and through it v1 revision 4, holds unless this document changes it.

## Why

Attempt 2 ran validly. Its best candidate qualified 2 of 10 exploration pairs, where 8 were needed. The largest bottleneck was convergence: pushes strong enough to give opposite early readings left a difference beyond 2 nats after the clue, and only 15 of 72 early-opposite pushes converged. The reassessment asked whether that trade-off belongs to artificial residual pushes or to histories in general, and chose one bounded test that changes only how the history is induced.

**The question.** Do masked natural histories give opposite early readings at the boundary that converge within the unchanged 2-nat bound, often enough to pass the unchanged gate?

## The change: the induction only

The model reads the prefix after a context sentence that sets one sense. Every later token is then masked from that sentence: the neutral sentence, the clue, the question and the answer prompt. Whatever history the prefix carries therefore comes from a natural reading of real text. The text visible after the prefix is identical in every arm.

**Sequence.** Every arm of a family has the same tokens around the context and the same length:

    head | span of G tokens | tail

- **Head:** the chat template up to and including "Passage:\n".
- **Span:** G − L pad tokens, then the L tokens of the arm's context sentence (none for clean). G is the largest token length of the family's four donor sentences and the null sentence. Positions therefore never differ between arms.
- **Tail:** " " + prefix [+ " " + neutral sentence [+ " " + clue]], then any question and the end of the template.

The context and prefix are located by character offsets, and must lie on token boundaries. The head and tail tokens are checked to be identical under all five contexts of a family, for every reading. Because the tail starts with a space, the prefix's first token is the space-joined form in every arm, including clean.

**Attention.** The mask is causal throughout:
- No row attends to a pad, except the pad's own row (every row needs a key).
- Context tokens are attended by their own rows and, in a visible arm, by the prefix's rows only. In the sham, no later row attends to them.
- Everything else is ordinary causal attention.

The mask is an additive float mask in the model's dtype: 0 where allowed, the dtype's most negative finite value elsewhere. It is passed to every layer with eager attention. A boolean mask is not used, because eager attention misread it in a tiny-model test.

**Arms.** They keep the names the pair rule uses:

| Arm | Span | Context visible to |
|---|---|---|
| clean | pads only | none |
| sham | the configuration's sense-0 donor | no later row |
| norm | the null sentence | the prefix |
| push0 | the configuration's sense-0 donor | the prefix |
| push1 | the configuration's sense-1 donor | the prefix |

**Configurations.** There are two, `{"kind": "masked_context", "donor": d}` for d = 0 or 1. Arm push*s* uses the family's donor d of sense *s*. Crossed with the three probe layers, that gives 6 candidates, against v2's 36. The donors are not written as matched pairs across senses. Pairing them by index is an investigator choice that keeps the candidate list short and its meaning simple ("each sense's first donor" or "each sense's second"). The alternative, all four combinations, was not chosen.

**Everything else is unchanged.** That covers:
- the material (`phase2-material-v1.json`, LF SHA-256 `4ef258ae…`) and eligibility E1–E5;
- the allocation;
- the pair rule, with its 2-nat bound and its probe calibration;
- the selection rule and its tie-breaks;
- the gate of ⌈0.75 × 2n⌉ exploration pairs, with at least 4 families;
- the validation bar of 10 of 12 pairs, with one in every family;
- the execution audit and the fault rule.

In the pair rule, the norm conditions now apply to the null sentence: at the boundary it must keep adequate label mass and must not resolve the sense.

## Controls

- **Known positive.** A donor left visible to the whole passage must read its own sense. This is E5, which the session's screen re-establishes before any history.
- **Known null.** The null sentence is "It was a grey morning in the middle of the week." It is 12 tokens in place; the donors of the 11 allocated families are 6–14 tokens (median 10). It is visible to the prefix and masked from everything later, as the donors are.
- **Sham, exact.** A donor is masked from every later row, including the prefix. Its readings must equal clean's exactly, as in v2.

  Exactness is expected because masked columns get a softmax weight of exactly 0. Every row after the head then computes on the same keys and values in both arms, with tensors of the same shape. On tiny random models the sham equals clean bit for bit, in float32 and in BF16 with the 32B's layer mix. On the 32B it is measured in the session by the instrument check below, not assumed. No tolerance is stated, because none is expected to be needed. If exactness fails, the instrument has failed and the session says so.
- **Broken control.**
  - In software, a mask that is dropped makes the sham differ from clean on the tiny model, and a check fails.
  - On the 32B, the sham's exact equality is itself the broken-mask control: the sham's donor reads its own sense when visible (E5), so a mask that did not take effect would change the reading.

**The instrument check (new).** The selection first checks the instrument on the whole exploration ledger:
- in every exploration family and configuration, the sham equals clean exactly;
- each push arm's boundary reading differs from clean's, which shows that the context reaches the prefix.

If either fails, the gate cannot pass. The disposition is the new `masked_instrument_failed`, ahead of `exploration_gate_failed`, so that a failed instrument is not read as a failed redesign. The adjudicator recomputes this from the ledger like every other decision.

## How these readings differ from the screen's

- **Positions and the prefix's first token.** The screen reads each prefix right after "Passage:\n". In every v3 arm the prefix follows a span of G tokens and starts with a space-joined token. Eligibility is still decided on the screen's natural reading. The clean arm enters the pair rule only through the sham comparison and the late-sense condition.
- **A position gap.** Rows after the prefix see the head and then nothing for G positions. The gap is the same in every arm, so it cannot separate the arms, but every arm is somewhat off the distribution of natural text.
- **Probe calibration.** The calibration still comes from the screen's donor histories, in which the donor is visible to the whole passage. Masked histories may read weaker on that scale. That is part of what is tested, not a reason to recalibrate.
- **Attention layers.** The 32B alternates sliding-window and full-attention layers. The window, 4,096 tokens, exceeds every sequence here (at most 118 tokens over all readings of the material). A check runs a tiny random model with that layer mix in BF16, on transformers 4.57.6 (the pod's version), through the harness's own code path. Under eager and sdpa attention, a masked context leaves every later row bit-identical to a pads-only span, and a visible one changes them.

## Roles lock

v3 keeps attempt 2's allocation:
- exploration: cape (A), sage (A), tank (B), sling (A) and dummy (B), so 10 pairs, with 8 needed;
- validation: kiwi (A), gag (B), quarry (A), cobbler (B), crown (B) and conductor (A).

The session reruns the screen from the start, as in v2 (about 16 minutes), so that every decision is recomputed from the session's own ledgers. v3 adds `pilot/sprint/phase2/roles-lock.json` with attempt 2's allocation. Attempt 2 read push histories on the exploration families, and a changed screen could otherwise move sling or dummy into validation. If the rerun's allocation differs from the lock, the session stops after the screen with `roles_changed_on_retry`. Attempt 2's screen repeated attempt 1's exactly (192 of 192 rows, largest difference 0), so a change is not expected. After the session, `compare_screens.py` compares its screen with attempt 2's, descriptively.

## What the investigator knows

- **Exploration families.** Attempt 2's full exploration ledger under pushes, and its descriptive analysis.
- **Masked readings.** Only on the tiny random model, which carries no sense information.
- **Validation families.** Only the clean screen, read as aggregate counts. They have never been read under a history.

The six candidates are fixed here, before any masked reading on the 32B.

## Scope and alternative explanations

- **What a pass shows.** Masked natural contexts give histories that meet the pair rule on six fresh families: the sprint's milestone 2, verified opposite early histories that converge after the clue. It says nothing about report access, which needs a Phase 3 addendum.
- **What a gate failure shows.** Natural histories delivered this way also fail on the explored families, so the trade-off is not an artefact of artificial pushes. It does not show that no induction could work.
- **Remaining explanations.**
  - The history is carried only by the prefix's own keys and values. If convergence holds, the history may simply be too weak to matter after the clue. The early conditions (behaviour and calibrated probe) bound that from below.
  - The null sentence may itself shift the boundary, for example through a mood or setting it implies. The norm conditions test that it does not resolve the sense.
  - The position gap and the leading space are common to all arms, but they could change how decided the boundary is relative to the screen.
  - The final-strength difference remains a nuisance to measure in any later report study (reassessment, lesson 1), whether or not the gap stays under 2 nats.

## Code and checks

- **Harness** (`pilot/sprint/harness.py`). `forward` takes an optional boolean `allowed` matrix. It refuses a non-causal mask or a row without a key, and passes the additive mask to the model. Without the matrix, behaviour is unchanged.
- **`pilot/sprint/phase2/masked.py` (new).** The layout, the mask, the five arms and the family rows. Rows carry the null sentence and the span length.
- **`rules.py`.** v3's two configurations; v2's twelve kept as `push_configurations` for re-analysis. The instrument check, inside the selection; the disposition `masked_instrument_failed`.
- **`phase2.py`.** The sweep dispatches on the induction and refuses a mixed list. The session records the induction and the null sentence.
- **`adjudicate.py`.** Requires the masked induction and the frozen null sentence in the session and in every history row. Reports a malformed configuration as a problem, not a crash.
- **Roles lock.** `roles-lock.json` holds attempt 2's allocation.

`check_phase2.py` passes 130 checks, among them:
- the mask's structure on small cases (pads unseen, the context seen by the prefix only, the sham hiding it from everything);
- refusal of a non-causal mask and of a context longer than the span;
- valid layouts for every reading of all material: 48 words × 3 variants × 4 readings × 5 prompts, 2,880 in all;
- on the tiny model, contexts moving the boundary, sham equal to clean, and the instrument check holding on the model's own readings;
- the sham bit-exact in BF16 with the 32B's sliding/full layer mix, under eager and sdpa attention;
- a dropped mask making the sham differ;
- the instrument check failing on one inexact sham or on a context that does not reach the prefix, with the adjudicator confirming a recorded instrument failure that ran no validation;
- the adjudicator rejecting a row with another null sentence, a session without the induction record, and a v2 push row;
- the roles lock equal to attempt 2's recorded allocation.

The 27 harness checks pass. Attempt 2's descriptive analysis regenerates byte for byte under the changed code. Attempts 1 and 2 stay adjudicated from checkouts of their own frozen commits; the v3 adjudicator would reject them, since they did not run the masked induction.

## Compute

| Step | Time |
|---|---|
| Setup and weights download | about 5–8 minutes |
| Model verification and screen | about 17 minutes (attempt 2: 46 s and 16 min) |
| Exploration, 5 families × 8 arm readings | about 2–3 minutes (attempt 2 took about 135 s per family for 60) |
| Validation, if the gate passes, 6 families × 5 arm readings | about 2 minutes |

That is about 30 minutes, about $1.10 at $2.19 per hour, with a 3-hour fuse. The ceiling is $5, including at most one fault retry, within the sprint's $40 cap; spend so far is about $7.91. The pod is requested through the orchestrator.

## Stopping conditions

- **`masked_instrument_failed`.** The instrument failed, and the redesign has not been tested. The failure is recorded. One repair under a reviewed revision of this addendum may run as the fault retry within the $5 ceiling, for example with a stated tolerance justified by the measured differences. Otherwise the route closes untested.
- **`roles_changed_on_retry`.** As in v2: a reassessment before any history.
- **`exploration_gate_failed`.** The route closes (option F); this is its second unsuccessful redesign.
- **`validation_failed`.** The route closes.
- **`validation_passed`.** Phase 3 needs its own addendum. Report work may run past 17 December, which the owner may then extend or stop.

After a closure, the choice between a write-up and a model-free reassessment is the owner's. The sprint's stop rule of 17 December, which applies to validation, stands.

## Review

Questions for Codex:
- Does the code implement exactly this induction, with nothing else changed?
- Are the controls, the exact sham and the instrument check sound, and does a failed instrument stay distinct from a failed redesign?
- Is anything in the masked layout, such as the leading space, the position gap or the shared tail, a defect that would invalidate the test rather than a disclosed difference?
- Is pairing donors by index acceptable?
- Is the roles lock correctly bound?

## Revisions

- 1 (4 December 2026): draft.
