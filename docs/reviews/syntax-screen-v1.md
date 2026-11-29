# Independent syntax-screen design and truth review

29 November 2026. Fresh reviewer `/root/syntax_design_review`, two bounded rounds before any screen inference. Round 1 concerned draft `e202d13`; round 2 concerned the exact corrections described below. Filesystem tools were unavailable in the reviewer context. It reviewed complete supplied source excerpts, not repository files or executed code; it explicitly did not claim execution approval or completion of the full file-based review workflow. No model outputs, weights or confirmation material were available.

## Questions and material supplied

Assess the twelve exact passage pairs, their person choices, question stems/predicates, four-view semantic scoring, two-view yes/no scoring, candidate order, balanced truths, pair gate, three replays, corruption fixtures, independent sampling unit, eligibility and stop rule. Independently reconstruct all roles; identify entailment errors, shortcuts, unsupported claims and concrete fixes. Return at most 600 words in round 1 and 400 words in round 2. The second round listed every changed passage/question and all six reversed candidate mappings. No outputs were supplied or read between rounds.

## Round 1 findings

The reviewer held the freeze. Two NP/S arm-1 statements used nonfactive reports: hearing that a singer thanked a host and believing that a lawyer visited a cabin. They did not entail actual events, so the original event questions and a No answer for the other person were not secure. Replace with factive constructions or explicitly test attributed propositions, then review before inference.

It also found avoidable paraphrase assumptions: being photographed did not establish who physically operated a camera, and being called could mean contacted, summoned or named rather than a telephone call. Use the original action sense. All initial arm-0 truths were candidate 0; grammatical markers could therefore predict a fixed index. Counterbalance candidate order and restrict interpretation to canonical contrasts unless additional counterexamples are tested. The numerical gates are operational calibration choices, not chance-calibrated tests. Candidate reversal must check sign conversion and token alignment; replays establish repeatability, not meaning.

## Changes and round 2 findings

Replaced heard/believed with discovered/noticed; replaced called in the reduced relative with interviewed; used photographer/photographed questions without camera-operation claims. Yes/no now asks whether this sentence identifies a candidate as the stated actor, not whether every other possible event failed to occur. Candidate order is reversed in scenarios 2 and 4 of each category, with explicit expected labels `[1,0]`; scenarios 1 and 3 retain `[0,1]`. Pair contrasts sort by evaluator person index rather than arm index.

The reviewer independently reconstructed these actor pairs, in arm order:

| Category | Scenario 1 | Scenario 2 | Scenario 3 | Scenario 4 |
| --- | --- | --- | --- | --- |
| NP/Z | pilot / sailor | baker / painter | actor / dancer | coach / runner |
| NP/S | analyst / banker | teacher / singer | doctor / lawyer | author / editor |
| MV/RR | tourist / guide | guard / thief | chef / waiter | driver / rider |

It found no remaining validity-critical truth error in the corrected excerpts and considered them suitable to freeze for the narrow clear-role screen. That disposition does not verify files or runtime. Candidate-order balancing addresses the fixed-index shortcut; marker-plus-mention-order strategies remain possible and must bound the claim. Before inference, verify label-oriented paired differences, all positive/null/broken alignment controls, and freeze materials/scoring/gate/stop rule together. No further wording redesign was recommended.

## Investigator disposition and implementation verification

Accepted all findings. The actual JSON uses exactly the corrected strings and explicit reversed mappings. `screen.TRUTH` stores the separately reconstructed actor ledger; loading rejects a mismatch with authored indices. `screen.summarize` constructs an expected-person-to-row mapping before taking each raw contrast. Its full-ledger known-positive fixture qualifies all twelve pairs, including reversed candidates. The known-null and seven corruptions fail: omission, duplication, swapped evaluator truth, changed cue text, shifted causal index, candidate reversal with a stale margin, and a reversed semantic view concealed among other correct views. The real continuation fixture checks +6/-6-nat sign conversion and boundary errors. Tokenizer-only preflight covers all 36 planned rows, 216 views and both candidate formats, and verifies identical candidate IDs across paired and no-passage contexts. Scored candidate tokens/positions are bound to the saved preflight layout during execution and audit.

Both rounds are closed: corrected truth and score orientation address the critical issues; canonical-template shortcuts and finite three-category uncertainty remain explicit limits. No independent executed code review is claimed. A pass would support agent-role discrimination on these predefined clear contrasts; it would not establish general syntax competence, online revision, historical persistence or introspection.
