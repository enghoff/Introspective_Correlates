# Question-only shortcut on the proposed published-data adaptation

29 November 2026. A fixed rule using only the question's first word recovered **144/144 supplied labels (100%)**, including **72/72 complete question pairs**, on the primary available contrastive CSV. Constant Yes recovered **72/144 (50%)**; nominal binary guessing is 50%. This is an exact count on exposed development data, with no sampling uncertainty for these files or demonstrated population generalization. No natural model was run. High raw accuracy on this unchanged artifact cannot establish sentence-dependent comprehension.

The rule is Did → No, Was → Yes, otherwise abstain. The predictor receives only the question text, without the passage or evaluator fields. It covers 144/144 primary questions, with inverted prediction correct on 0/144. Each of the three construction categories contributes 48/48 correct questions and 24/24 both-correct pairs. Supplied column labels are not independently verified linguistic truths. The proposed use of this artifact as a standalone qualification gate is rejected; it supplies no sufficient benefit for acquiring another model on that rationale.

The separately reported mixed CSV is a negative comparison for this particular shortcut: 144/288 correct questions (50%), 0/144 both-correct pairs, 288/288 covered; all questions start Did. The True subset has 72/144 correct questions and 0/72 pairs; False has the same counts. Each flag/construction cell has 24/48 correct questions and 0/24 pairs. These results do not qualify the mixed dataset or justify switching datasets until a result passes. The two artifacts share underlying material and are not independent replications.

The [declared prescreen](../../published-qa-adaptation-v1.md) fixes the rule and outcome before full enumeration, following inspection of visible examples. This is not blind discovery or confirmation. Literal Did/Was/unsupported/empty checks and accounting identities ran; hash/metadata guards exist but no separate malformed-schema corruption runs are established. Exact input hashes plus independent named-column reconstruction bind the actual files. Protocol reporting omitted some crossed strata in the original summary; preserve that summary and supply the missing cells through the separate reconstruction below.

Command, exit 0 at base `f6f2332`, with dirty state and exact authored snapshots recorded:

```powershell
& 'D:/ic-data/venv/Scripts/python.exe' pilot/tests/audit_published_qa_shortcut.py --archive D:/ic-data/natural-case-source-v1 --output D:/ic-data/published-qa-shortcut-v1
```

[Fresh independent critique](../../reviews/published-qa-shortcut-v1.md) reconstructed all 432 retained event records directly from both CSVs without project imports and found no invalidating discrepancy in the narrow result. It identified the missing strata and limits above. The primary has 72 distinct question pairs but only 140 distinct question strings; mixed has 75 distinct pairs across 144 rows (69 repeated twice, six once). These counts do not establish a complete family partition.

Retain [original summary](summary.json) and [supplementary strata/reuse reconstruction](strata-reconstruction.json). All original events, source and protocol bytes remain outside git at `D:/ic-data/published-qa-shortcut-v1`. Their SHA256 values and base commit are in the summary. No external dataset/question text is redistributed. This finding does not show that any model used the shortcut, that the paper's exact data equal this artifact, or that the paper's numerical results are wrong. P4/P5 remain unmet. Stop this bounded audit; do not tune another question rule or answer format.
