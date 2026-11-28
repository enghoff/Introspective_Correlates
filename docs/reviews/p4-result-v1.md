# Independent result review of the completed P4 v1 batch

Reviewer: fresh Codex agent `/root/p4_result_review`, 2026-11-28. Read-only, no inherited context. Reviewed the [frozen protocol](../pilot-protocol-v1.md), pair scorer, CUDA manifest and all-pair summary, and selected raw seal records.

## Prompt

Check the frozen gate, the strongest interpretation of the wax-seal trajectory, numerical and causal limitations, and the most useful next experiment without threshold tuning. Return at most 350 words. No edits, model runs or confirmation data.

## Reviewer response

The frozen v1 gate failed. **0 of 8 development pairs qualified**, across four ambiguity families. Two pairs had opposite as-assigned early preferences, both using the same seal prefix. Three pairs reached the correct late sense in both donor arms. Only the wax-seal ending met both endpoint criteria. Its final question-margin gaps were **2.023 and 0.906 nats**, against a bound of **2.000 nats per question**. The joint criterion has no meaningful chance baseline. The batch supports neither the prespecified existence result nor progression to P5.

On identical wax-seal text, the animal-donor arm showed an animal-to-wax preference reversal, while the wax-donor arm preferred wax at both measured boundaries. The no-question representation and order-averaged behavioral scores agreed at those boundaries. Both donor arms nevertheless chose A greedily on all eight early question/order branches. Averaging can cancel additive label bias, but order-invariant behavioral comprehension remains unverified. Clean, sham, and norm arms were jointly unresolved early. The final margins leave confidence equivalence unestablished. First-clue-token surprisal was 2.228 versus 1.592 nats for animal versus wax induction. Both readouts could recover transferred donor information, and no reports were elicited. This single case gives no population estimate.

Freeze a fresh development redesign. Qualify a second behavioral format using semantic continuations, test option-order interactions on disjoint known-sense controls, and require clean and sham final convergence for both endings. Compare the donor swap with a separately derived, context-diverse localized sense perturbation and a matched nuisance control. Keep the margin bound fixed. After feasibility passes, selectively block post-clue access to the patched prefix while verifying preserved final meaning, and check whether any report effect survives measurable retrieval of the earlier sense.

## Investigator response

Verified the greedy outputs and retained the limitation in the result. The model's early A preference across option orders prevents treating the order-averaged margin as a chosen answer. The late animal-donor arm also chose A in all four individual branches. Added the lack of demonstrated order-invariant comprehension and limited interpretation of the surprise measure. The v1 outcome stands at zero qualifying pairs. The [next qualification design](../p4-redesign.md) targets the observed positional bias and representation mismatch on fresh families while retaining the original result and comparison threshold. P5 remains gated.
