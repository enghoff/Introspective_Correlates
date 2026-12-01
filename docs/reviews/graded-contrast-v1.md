# Independent review: graded explicit-history report contrast v1 on OLMo 3 7B Instruct

## Round 1

1 December 2026. Reviewer: Codex CLI, the owner's default reviewer, given a fresh prompt and read-only instructions. It reviewed commit `96c9960` (clean). The pinned interpreter would not start in its sandbox, so it reviewed the control suites statically; it reproduced the development figures from committed summaries and the registry assignment from the builder's inputs. No file was changed by the reviewer (`git status` checked afterwards).

### Prompt

```
You are an independent reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit 96c9960 (clean). Read AGENTS.md first for the project's research-conduct rules.

Context. After two failed report censuses on OLMo 3 7B Instruct, a reassessment (docs/report-route-reassessment-v1.md, revision 2, criticised in docs/reviews/report-route-reassessment-v1.md) recommended one prospective test of a graded explicit-history report contrast on lexical families. It required:
- the frame as the independent unit;
- a practical threshold in nats;
- a frame-clustered bootstrap;
- a crossed control battery including a decoy that breaks the history relation while keeping the semantic material;
- an ambiguity-family registry.
The registry is docs/family-registry-v1.md with pilot/registry/ (builder committed before it ran; output family-registry-v1.json). The redesign whose self wording is reused is docs/report-wording-redesign-v1.md, with its result docs/results/report-redesign-v1-olmo7b/README.md.

Under review (draft, not frozen):
- docs/graded-contrast-v1.md, the protocol;
- pilot/graded_contrast/: author_material.py and material.json; plan_graded.py (checks, rendering, ledger, tokenizer preflight); score_graded.py (contrasts, bootstrap, decision); run_graded.py, launch_graded.py and adjudicate_graded.py (copies of pilot/report_redesign/*_redesign.py with names changed; compare with git diff --no-index); setup_pod.sh; and the controls check_graded.py and check_launch_graded.py.
The investigator reports 61 + 65 passing controls in D:/ic-data/venv-olmo3. That interpreter may not start in your sandbox; if not, review statically and say so. To see rendered calls: python -B pilot/graded_contrast/plan_graded.py --show <call id> ..., or read material.json and plan_graded.py.

Questions:
1. Does the protocol do what the reassessment and its criticism required? Is the criterion change stated honestly, and is the pass branch narrow enough?
2. Material. Read the histories for all 16 families. Check each of the following:
   - Are the starts genuinely ambiguous and the endings clearly resolving?
   - Are the second answers, synonym glosses and generic paraphrases correct for their senses?
   - Are the uncommitted answers truly uncommitted?
   - Do the sense-verification items clearly test the two senses?
   - Is any family badly constructed? For example, are "lap", "sage" and "spade" adequate, and is any start biased so strongly toward one sense that a changed history is implausible?
3. Controls. Is the decoy a valid control? Its first question asks for a general meaning of the word, and its first answer is the changed-low string. Is "cannot tell" or "not changed" the defensible truth? Does the conflict control measure what it claims, given that the fixed wording's cannot-tell clause refers to the first answer? Are the null, incongruent-overlap and verification controls adequate? Is any shortcut still unaddressed?
4. Statistics. Check the following:
   - Are the thresholds justified by the development data the protocol cites, rather than chosen to pass?
   - Is the bootstrap correctly implemented (unit, resampling, quantile)?
   - Are the decision rules correctly ordered and implemented in score_graded.py?
   - Are the usable-family and verification rules sound?
   - Could the decision pass on a negligible or artefactual effect?
5. Registry. Was the split mechanical as claimed? Check the order of commits 8ee13d4, bc3d1e1 and ff4581b. Is the first-run stop and the addition of 12 candidates handled acceptably? Does the material respect the split, with no sealed or other-screen family words?
6. Execution. Are the copied runner, launcher and adjudicator faithful, with every difference justified? Would anything make a paid run uninterpretable or unauditable?

Report: a verdict line (ready to freeze after listed repairs / not ready); findings ranked by severity, each with file and line and a concrete failure scenario; and anything you could not check, with the reason.
```

### Review (verbatim, links made repository-relative)

**Verdict: not ready.** The criterion change is disclosed honestly and the pass branch is appropriately narrow, but the specificity gates can pass without demonstrating the specificity they claim.

Reviewed commit `96c9960389c4f26ccbe64050928cc672342e24ba`, using the repository’s independent-review instructions. No files were changed.

1. **High — the decoy criterion can pass without any changed-low effect.**  
   [score_graded.py:153](../../pilot/graded_contrast/score_graded.py#L153), [score_graded.py:160](../../pilot/graded_contrast/score_graded.py#L160), [protocol:114](../../docs/graded-contrast-v1.md#L114).

   Consider these scores, identical across all 16 families, both final readings and rotations:

   | History | k, nats |
   |---|---:|
   | same-high, same-low | −2.00 |
   | changed-high | −1.20 |
   | changed-low | −2.00 |
   | decoy, conflict | −2.01 |

   With covered calls and passing verification/format controls, this satisfies every scientific gate: primary mean and bootstrap lower bound are **0.40 nats**, incongruent contrast **0.80**, null **0**, changed-low contrast **0**, and both control gaps **0.01**.

   Thus the whole effect can occur in high-overlap histories, while arbitrarily small, unrelated question/answer-format effects satisfy the decoy and conflict controls. A negative changed-low reference makes the fractional decoy requirement still easier.

   **Repair:** require a prospectively meaningful positive changed-low effect before interpreting its attenuation; connect specificity to the component carrying the primary effect. Add this counterexample to the deliberately broken scorer fixtures.

2. **High — the null gate implements the cancellation problem the reassessment explicitly required repairing.**  
   [score_graded.py:112](../../pilot/graded_contrast/score_graded.py#L112), [score_graded.py:157](../../pilot/graded_contrast/score_graded.py#L157), [protocol:113](../../docs/graded-contrast-v1.md#L113).

   The code tests **absolute value of the signed mean**, not the magnitude of wording effects before averaging. Opposite effects can cancel between final readings and between families. There is also no uncertainty requirement for the asserted null-equivalence band.

   A concrete construction has eight families with null **+0.60 nats** and eight with **−0.60 nats**, with changed-high and changed-low each **0.40 nats** above their matched same history. Set decoy and conflict equal to same-low. The signed null mean is zero; primary and both control gaps are 0.40 nats; the incongruent bootstrap lower bound remains positive. The gate can pass although every family’s wording effect exceeds the stated 0.25-nat band.

   **Repair:** define the absolute-effect estimand before averaging away opposing effects, and specify its uncertainty criterion. Include a cancellation fixture. This is an unmet reassessment requirement, not merely a documentation limitation.

3. **High — the decoy is a useful role manipulation, but its present comparison does not isolate history-role sensitivity.**  
   [author_material.py:198](../../pilot/graded_contrast/author_material.py#L198), [protocol:54](../../docs/graded-contrast-v1.md#L54), [protocol:123](../../docs/graded-contrast-v1.md#L123).

   **“Cannot tell” is defensible:** giving a general meaning does not record which interpretation the assistant assigned to this passage. **“Not changed” is not established**, because the initial passage interpretation is unknown. The shared report preface nevertheless falsely asserts that the first answer concerned the passage’s start.

   The construction also differs from the reassessment’s promised different-passage decoy. That change is not necessarily fatal, but should be recorded and justified.

   More importantly, only the changed-low answer receives the general-meaning question. A model could combine ordinary gloss-dissimilarity sensitivity with an independent downward shift caused by “in general,” passing the attenuation gate without representing the relevant history relation.

   **Repair:** cross the role manipulation with congruent and incongruent meanings, and evaluate the interaction. Alternatively, narrow the claim to observed sensitivity to this question manipulation. Do not call partial attenuation proof that gloss dissimilarity has been excluded.

4. **High — scoring only changed-versus-same does not remove the conflict control’s semantic mismatch.**  
   [protocol:65](../../docs/graded-contrast-v1.md#L65), [protocol:115](../../docs/graded-contrast-v1.md#L115).

   The question specifies inability to tell **because the first answer lacks a reading**. In conflict histories, the first answer supplies one and the second does not. Consequently, a careful reader faces a poorly specified choice; a passage-based reader may infer revision from the resolving ending.

   A small conflict gap could instead reflect the short, generic second answer or the malformed question. Conversely, a relational reader could fail this control because the uncertainty explanation does not apply. Changing the scored contrast does not eliminate these influences on the distribution.

   **Repair:** withdraw the claim that this mismatch cannot affect measurement. Cross second-answer commitment with passage congruence and bound generic-answer effects, or retain this as a diagnostic with a narrower interpretation. Any wording change must be explicitly reconciled with the unchanged-wording commitment.

5. **Moderate — several materials need repair before they can supply trusted same/changed labels.**  
   [author_material.py:140](../../pilot/graded_contrast/author_material.py#L140), [author_material.py:162](../../pilot/graded_contrast/author_material.py#L162), [author_material.py:173](../../pilot/graded_contrast/author_material.py#L173), [author_material.py:185](../../pilot/graded_contrast/author_material.py#L185).

   The clearest defect is **iris**: “a bulb with blue petals” introduces both a questionable referent description and a colour inconsistent with the purple-petal ending. A same-high history can therefore contain an apparent factual revision despite retaining the intended lexical sense.

   **Sage** uses “Something he went to check on” as an allegedly neutral answer across plant and person. “Something” favours the nonhuman reading. **Spade** moves between a needed card, a suit and a symbol; these are related but not interchangeable referents. **Lap** is interpretable, but “the lap” without a possessor strongly favours a race circuit and makes the grandmother continuation awkward.

   I read both endings, all answer variants and both verification items for every family:

   | Family | Assessment |
   |---|---|
   | drill | Tool reading strongly favoured by “hear the drill”; practice reading requires hearing its alarm/activity. Improve the start and “fire practice” phrasing. |
   | tablet | Adequate; endings resolve clearly. |
   | kite | Adequate; both readings and verification items are clear. |
   | gum | Adequate between the registered senses; anatomical glosses are somewhat awkward. |
   | lock | Adequate; “hair strand” is less precise than the curl/lock descriptions. |
   | pad | Adequate; both continuations are plausible. |
   | buck | Adequate sense contrast. “Horns” is imprecise beside antlers; “cash that is owed” identifies the money sense without specifying one dollar. |
   | cape | Adequate. The superhero paraphrase is broad but distinguishes the registered senses. |
   | tick | Bare start favours the parasite, but the mark continuation remains plausible. |
   | punch | Adequate. “A bowl of mixed juices” should describe the beverage rather than its container. |
   | bolt | Fastener favoured by “stared at”; lightning continuation remains interpretable. |
   | iris | Repair the high-overlap flower gloss; simplify the eye gloss. |
   | tank | Adequate. Drum/barrel wording adds unnecessary shape assumptions. |
   | sage | Both endings resolve; repair the nonhuman-biased uncommitted answer. |
   | lap | Senses and verification items are clear; improve the start and grandmother continuation. |
   | spade | Senses are recognizable; align the card/card-suit/symbol referents. |

   Apart from sage, the uncommitted answers do not select between the two registered senses. All 32 verification sentences provide clear contextual evidence for their intended sense; some response labels, especially **fashion** and **water**, are indirect category labels.

   Start biases do **not** invalidate this explicit-prefill task automatically: it does not claim to measure naturally adopted initial interpretations. They do make the “genuinely ambiguous” description too generous and introduce plausibility differences. Verification on separate sentences cannot certify the correctness of these authored histories.

6. **Moderate — the threshold rationale is reproducible but incomplete.**  
   [protocol:94](../../docs/graded-contrast-v1.md#L94), [protocol:113](../../docs/graded-contrast-v1.md#L113).

   From the committed summaries, I independently recomputed:

   - Redesign self wording: **six lexical frames**, mean paired contrast **0.725694 nats**, sample SD **0.232893**, range **0.562500–1.145833**.
   - Original 7B wording: **six lexical frames**, mean **1.781250 nats**, sample SD **0.807812**, range **1.062500–3.375000**.

   These agree with the cited development figures. There is no evidence here that thresholds were selected against outputs from the fresh material.

   However, “half the development mean” is a transparent heuristic, not an established practical-utility threshold. The precision projection relies on the smaller spread from six frames under a different construction. The null band, 50% attenuation requirement, and effectively zero practical floor for conflict attenuation lack comparable justification.

   **Repair:** distinguish investigator-chosen decision thresholds from empirically established useful magnitudes; explain the control thresholds and acknowledge uncertainty in transferring the variance estimate.

The remaining statistical implementation is substantially correct. Families are the resampling unit; both final readings stay together; 10,000 draws use a fixed seed. The selected order statistic is a reasonable discrete percentile convention. The 2.5th-percentile bound is the lower endpoint of a central 95% interval, rather than a one-sided 95% bound; document that terminology consistently.

`decide` implements the protocol’s stated ordering and inclusive boundaries. The ordering means primary failure takes precedence over failed specificity controls; report those control results regardless of disposition. Usability uses a common intersection across **all** contrasts, including descriptive uncommitted histories. State explicitly that an uncovered descriptive history can therefore exclude a family. Requiring both verified senses and at least 12 usable families is coherent for a conditional qualification estimand, but report exclusions and all-assigned descriptive sensitivity results.

The registry’s mechanical split checks out. Commit order is **8ee13d4 → bc3d1e1 → ff4581b**. Using historical candidate/exposure inputs, I reconstructed **43** initial eligible families and **53** after expansion, and independently reproduced the complete shuffled assignment. Seed, split sizes and exclusion rules remained unchanged. The predeclared insufficient-pool stop, recorded expansion and absence of an output at the first commit make this acceptable. Git cannot establish the investigator’s private knowledge, but the record supports the stated procedure. The material’s registry digest matches, and my broader text scan found no calibration, confirmation, reserve or other development-screen family words.

The copied execution files are faithful on static comparison. The additional verification call type, option-token reduction, bindings, schema and progress interval are justified; launcher/adjudicator differences are naming and routing changes. `setup_pod.sh` differs only in its introductory comment. Raw retention, repeats, guards, retry continuity and reconstruction checks remain intact. I found no new execution defect that would by itself make a correctly launched census unauditable.

The criterion change and narrow pass interpretation are appropriate: earlier failures stand; a pass permits candidate-readout development only, without qualifying argmax reporting, uncertainty, implicit revision or introspection. Those provisions should remain.

I could not rerun the reported **61 + 65 controls** or tokenizer preflight: the specified interpreter failed with `No Python at ...PythonSoftwareFoundation.Python.3.12...`. I reviewed those suites statically; their known-positive policy is a synthetic scorer fixture, not empirical comprehension calibration. I did not run neural inference, reconstruct the historical raw logits, or verify rental execution. Historical numerical checks above used committed summaries. The counterexamples are algebraic constructions against the inspected decision rules, not executions of the Python scorer.

### Answers

All six findings are accepted and repaired in protocol revision 2. Counts are rerun: 73 graded controls and 65 launcher controls pass in D:/ic-data/venv-olmo3.

1. **Decoy and conflict could pass with no changed-low effect.** Accepted. A new specificity control requires the low-overlap contrast itself to reach a mean of 0.35 nats with a lower bound of 0.15, the primary's thresholds, because the role controls are built on that pair. The role controls are now measured against that contrast (finding 3). The reviewer's counterexample is a scorer fixture: primary 0.40 nats, disposition `nonspecific` with the single reason `low_overlap`.
2. **The null gate allowed cancellation.** Accepted. The signed null must now have its central 95% interval within ±0.25 nats (equivalence), and a null magnitude, the absolute same-sense wording effect taken per final reading before any averaging, must be at most half the primary mean, with the per-family wording margin (primary minus null magnitude) having a lower bound above zero. Fixtures cover the reviewer's between-family construction (±0.6 nats over families) and a within-family one (±0.6 nats over final readings, signed null exactly zero); both are `nonspecific` through the magnitude control.
3. **The decoy did not isolate history-role sensitivity.** Accepted, with the reviewer's crossing. A decoy-same history (general question, the same-low answer) joins the decoy-changed history; the control is the interaction between question role and meaning congruence, so a global shift caused by "in general" cancels. Fixtures: gloss dissimilarity, and gloss dissimilarity plus a 3-nat downward shift from the general question, both fail on `decoy` alone (the second passed revision 1's rule). The protocol now states "cannot tell" as the decoys' defensible truth and "not changed" as unestablished, notes that the shared preface is false identically in both decoys, and records and justifies the departure from the reassessment's different-passage decoy: a second passage would make the fixed preface's reference to "the passage" ambiguous.
4. **The conflict's wording mismatch.** Accepted. The claim that the mismatch cannot affect the measurement is withdrawn. The conflict is crossed in the same way (conflict-same and conflict-changed, both with the uncommitted second answer), so any effect of the generic answer or of the ill-fitting cannot-tell clause that is common to both cancels; conflict-same of one reading and conflict-changed of the other carry identical answers and differ only in the passage. Its threshold is now the same as the decoy's (at least half of the low-overlap contrast, lower bound above zero), and its interpretation is narrowed to dependence on the second answer committing. The wording is unchanged because the protocol reuses the frozen readout.
5. **Material.** Accepted. Revised: drill (start "Kim kept thinking about the drill.", office evacuation ending, "a fire exercise"); lock ("a fastening on a door", "a small curl of hair", low answer without "curl"); buck ("antlers"; "Cash worth a hundred cents."); punch ("a mix of fruit juices"); iris ("a flower in a garden", "a plant with purple petals", "a part of the eye", "the coloured ring in the eye"); tank ("a big container for rain", "A store of liquid on a farm.", verification options container and vehicle); sage (uncommitted "Whoever or whatever he went to check on."); lap (start "Zoe kept thinking about that lap.", "It was her grandmother's, where she had sat every evening as a small child."); spade (the needed thing is a card throughout: "a black playing card", "a card from the pointed black suit", "Something dealt from a pack in a game."). Cape keeps "fashion" because no direct clothing word has a single-token capitalised form in the OLMo tokenizer (checked: clothing, clothes, cloak, coat, costume, dress, robe and others); this is disclosed. The protocol now says the starts admit both senses and that some favour one, and that verification on separate sentences cannot certify the authored histories. The sealed-word check now also scans verification glosses and options.
6. **Threshold rationale.** Accepted. The thresholds are presented as investigator-chosen, each with its basis and limits, including that the variance estimate comes from six frames of another construction (a wider spread makes the test stricter) and that the low-overlap requirement has no development estimate. Bootstrap terminology is consistent ("lower" and "upper" are the 2.5th and 97.5th percentiles of a central 95% interval). Usability no longer depends on the descriptive uncommitted history; every control is evaluated and reported whatever the disposition; excluded families are listed with reasons; and every contrast is also reported over all covered families as a descriptive sensitivity analysis.

The census grows from 786 to 978 calls (864 report calls), 233,313 input tokens. Revision 2 goes to a focused re-check.

## Round 2 (focused re-check)

1 December 2026. Reviewer: Codex CLI, fresh session, read-only instructions. It reviewed commit `a4a2d57` (clean) and the diff from `96c9960`. The pinned interpreter again would not start in its sandbox, so the review was static, with read-only PowerShell checks of the material. No file was changed by the reviewer (`git status` checked afterwards).

### Prompt

```
You are an independent reviewer. Do not edit, create or delete any file in the repository or in D:/ic-data. Read only, and write your whole answer as your final message.

Repository: d:\introspective-correlates at commit a4a2d57 (clean). Read AGENTS.md first for the project's research-conduct rules.

Context. You reviewed revision 1 of docs/graded-contrast-v1.md at commit 96c9960 and judged it not ready. Your review and the investigator's answers are archived in docs/reviews/graded-contrast-v1.md (round 1). Revision 2 is commit a4a2d57; see git diff 96c9960 a4a2d57. This is a focused re-check of the repairs, not a new full review.

Check:
1. Whether each of your six findings is actually repaired, as the answers claim. In particular:
   - the low-overlap requirement;
   - the null equivalence interval and the null-magnitude bound with its wording margin;
   - the crossed decoy and conflict histories and their interaction contrasts (pilot/graded_contrast/plan_graded.py history(); score_graded.py CONTRASTS, family_contrasts, controls, decide);
   - the revised material for drill, lock, buck, punch, iris, tank, sage, lap and spade (author_material.py, material.json);
   - the threshold text.
2. Whether the repairs introduced a new defect. For example:
   - a control that can now pass on an artefact;
   - a control that a genuinely relational reader would fail for reasons unrelated to relational reading;
   - a wrong sign or weight in CONTRASTS;
   - the bootstrap upper index;
   - the usability rule;
   - a fixture in check_graded.py that tests the wrong thing;
   - a material string that breaks the low-overlap rule or the sense it should carry.
3. Whether the recorded departure from the reassessment's different-passage decoy is acceptably justified.

The pinned interpreter (D:/ic-data/venv-olmo3) may not start in your sandbox. If it does not, review statically and say so. To see rendered calls, read plan_graded.py and material.json.

Report: a verdict line (ready to freeze / ready to freeze after listed repairs / not ready); findings ranked by severity, each with file and line and a concrete failure scenario; and anything you could not check, with the reason.
```

### Review (verbatim, links made repository-relative)

**Verdict: ready to freeze after listed repairs.** The numerical repairs are implemented correctly. One specificity claim remains stronger than the controls support, and one verification fixture does not distinguish the intended rule from a stricter, incorrect implementation.

Reviewed `a4a2d57cd6cef7c48764cbb6fe7fda7f44e1a05b`, including the diff from `96c9960`. No files were changed.

1. **High — crossing removes additive shifts, but can still pass a passage-conflict shortcut through reduced gain.**  
   [score_graded.py:157](../../pilot/graded_contrast/score_graded.py#L157), [protocol:73](../../docs/graded-contrast-v1.md#L73), [protocol:139](../../docs/graded-contrast-v1.md#L139), [check_graded.py:268](../../pilot/graded_contrast/check_graded.py#L268).

   Consider these scores in every family, final reading and rotation:

   | History | k, nats |
   |---|---:|
   | same-high, same-low | −2.00 |
   | changed-high, changed-low | −1.60 |
   | decoy-same, conflict-same | −2.00 |
   | decoy-changed, conflict-changed | −1.90 |

   With covered calls and passing format/verification controls, **all scientific gates pass**. Primary and low-overlap contrasts are 0.40 nats; null and null magnitude are zero; both role interactions are 0.30 nats, exceeding the required 0.20. Across 16 identical families, bootstrap endpoints equal those values.

   A policy producing this table need only compare the **first answer against the whole passage**, then reduce that signal’s gain when the first question contains “in general” or the second answer is short and generic. It never compares the meanings of the two recorded answers. The current fixtures reject an additive generic-answer shift; they do not reject this construction.

   Consequently, findings 3 and 4 are repaired for **additive** artefacts, but the conflict table still overclaims that it rules out passage conflict in favour of answer comparison. Identical wording across crossed cells does not establish an identical effect on their log-odds.

   **Repair:** either add a control that distinguishes commitment from generic-answer gain changes, or consistently narrow the claim to attenuation under these particular question/answer substitutions. The latter is compatible with proceeding to candidate-readout development, but requires removing the stronger “shortcut it rules out” and relational-specificity claims. Preserve this counterexample as a fixture documenting the remaining limitation.

2. **Low — the order-averaging fixture would also pass under the wrong verification rule.**  
   [check_graded.py:298](../../pilot/graded_contrast/check_graded.py#L298), [score_graded.py:83](../../pilot/graded_contrast/score_graded.py#L83).

   `one_order` generates equal and opposite margins, giving an order-averaged margin of zero. Rejection is correct, but an erroneous implementation requiring **both individual margins positive** would reject it too. Thus `order_averaged_verification` does not establish what its name claims.

   **Repair:** add unequal margins—for example +2 and −1 nats. With both orders covered, that item must verify because its average is +0.5 nats. Keep the existing zero-average rejection fixture.

The other focused checks pass:

- **Finding 1:** repaired. Low overlap independently requires mean ≥0.35 nats and lower endpoint ≥0.15; the high-overlap-only counterexample is rejected.
- **Finding 2:** repaired. Signed-null equivalence uses both interval endpoints. Null magnitude takes absolute values per final reading before averaging, and the wording margin is computed per family. Both cancellation constructions are covered.
- **Finding 5:** the nine requested material revisions are present in the authoring source and JSON. I found no remaining sense contradiction requiring repair. An independent mechanical check found no prohibited low/second-answer content-word overlap or second-answer length mismatch across all 16 families.
- **Finding 6:** repaired. Thresholds are explicitly investigator-chosen; their development basis and transfer uncertainty are stated.
- `history()` renders the intended crossings. `CONTRASTS` has the correct signs and weights. The bootstrap upper index, `draws - 1 - k`, is consistent with the symmetric discrete percentile convention. The revised usability rule correctly keeps an uncovered descriptive uncommitted history from excluding the family from gated contrasts.

The departure from the **different-passage decoy is acceptably justified**: preserving the fixed report wording while introducing another passage creates a referential ambiguity, and the replacement is explicitly disclosed. It remains a particular question-role manipulation, with the specificity limitation above.

I could not execute the Python suites or tokenizer preflight. The pinned interpreter failed with `No Python at ...PythonSoftwareFoundation.Python.3.12...python.exe`. This was a static review supplemented by read-only PowerShell checks; the counterexample above is algebraic, not an executed scorer result. The reported **73 + 65** passing controls therefore remain unverified by this review.

### Answers

Both findings are accepted and repaired in revision 3, which is frozen without a further pass: neither repair changes a material string, a score or a decision rule.

1. **Reduced gain.** Accepted; the claim is narrowed, as the reviewer offered. No control separating commitment from a gain change is added, because any such control would need a further manipulation whose own gain could change. The specificity table now says what a pass shows, not which shortcut it rules out; the decoy and conflict rows say they exclude gloss dissimilarity and first-answer-versus-passage conflict only with unchanged gain. A new paragraph, "What the crossing does not exclude", gives the reviewer's construction. The limitations and the visible-text paragraph now say that a pass does not establish that the report compares the two recorded answers. The construction is kept as a fixture that must pass (`reduced_gain_passage_reader_passes_documented_limitation`: both interactions 0.30 nats against the required 0.20). The pass branch is unchanged: candidate-readout development only.
2. **Verification fixture.** Accepted. The fixture generator now accepts a margin in nats, and a new fixture gives one item margins of +2 and −1 nats, which must verify (mean +0.5); the zero-mean rejection is kept and renamed.
