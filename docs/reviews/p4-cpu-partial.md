# Independent review of the interrupted CPU result

Reviewer: fresh Codex agent `/root/partial_result_review`, 2026-11-28. Read-only, no inherited context. Scope was the protocol, calibration summary, all preserved outputs for the lone complete pair and the pair scoring code.

## Prompt

Check the numerical interpretation, strongest result claim, remaining confounds, and the data that should change the next design. Return at most 325 words. The guard, not the pair outcome, stopped the batch. Make no inference about the other seven.

## Reviewer response

**Zero of one completed CPU development pairs qualified.** The memory guard stopped the batch with seven of eight planned pairs unscored. The joint criterion has no defined chance rate, and this single passage provides no population estimate. Clear-passage calibration passed at 11/12 against a 10/12 minimum. Individual binary choices have 50% guessing chance.

In the baseball-ending *bat* passage, the sports donor shifted both early readouts from the animal preference observed in clean and sham to sports. Relative to clean, the two question margins increased by 3.71 and 2.06 nats and the representation score increased by 2.25 anchor units. The animal-donor arm remained unresolved because its second question margin was −0.239 nats against the 0.35-nat magnitude requirement. After the clue, all eight arms favored sports behaviorally, but the representation readout still favored animal in five, including clean, sham and the animal-donor arm. The donor arms’ final behavioral gaps of 0.739 and 0.117 nats met the 2-nat bound. The early split, late convergence and clean/sham criteria failed.

The strongest claim is a one-direction shift in measured early preference under the sports donor for this passage. Both readouts can recover transferred donor information. The norm control also flipped the early behavioral preference while the representation stayed animal. Unresolved norm and same-sense donor controls therefore give limited specificity evidence. The sports donor increased first-clue-token surprisal relative to the animal donor by 1.27 nats, with no chance reference. That comparison leaves prediction difficulty as a possible confound for future report tasks.

Complete the frozen set with matching calibration. Qualifying pairs across at least two families and both correct-sense indices would support a limited report pilot. Repeated late clean/sham disagreement would motivate a fresh probe validated on ambiguous-to-clear transitions. Repeated early dependence on question wording or donor context would motivate fresh tests of question robustness or donor specificity, respectively.

## Investigator response

The [pair ledger](../results/p4-v1/cpu-partial-summary.json) has nine arms. All nine favored equipment behaviorally. Six retained an animal-probe preference, including the norm arm omitted from the reviewer's count. Retained the exact counts in the result. The reviewer correctly identifies the failed gates. The relative early margin changes and the first-token surprisal comparison are single-passage contrasts. This token is the start of the clue, so it need not measure semantic revision or surprise about the full clue. The norm arm remained jointly unresolved. No criteria or items will change in the CUDA run.
