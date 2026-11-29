# Independent audit of rendered v3 truth

On 28 November 2026, fresh read-only reviewer `/root/v3_truth_audit` labeled the exact three-family draft before any model outputs. The reviewer received a shuffled list of opaque IDs, exact passages, questions and both candidate answer pairs. The file hash was `eb3e0821d14871b883334f9da6673f7f22a3282352aa13486b6558e12f045ce3`. The reviewer had no access to the expected labels or generator.

## Prompt

Read only the blinded file. Determine the intended sense independently from each passage and the queried referent. Return the sense index or ambiguity for all 60 IDs. Check whether both questions and candidate sets target the same sense. Note semantic specificity and surface shortcuts. Use no model or GPU.

## Findings and disposition

All 60 labels agreed with the pre-existing intended senses, including 36 paired passages and 24 anchors. Both question stems queried the same person and term on the paired passages. Both candidate sets identified the same intended sense on all rows. These are finite authored controls. The labels are archived with their rendered-text IDs. [Exact labels](../../pilot/redesign/v3/truth-labels.json).

Some phrases add semantic detail beyond the sentence. The noise alternative can imply a nearby disturbance, tennis wording can narrow a generic striking implement, and musical-organ wording can imply specific size or construction. Some fruit descriptions identify the intended fruit via the word and choices. This calibration therefore measures sense-level discrimination with these fixed alternatives and reports all wording views. The paired role swaps and companion controls limit simple topic and position shortcuts. Fixed assignment syntax can still support a lexical lookup. Retain this limitation and assess transfer with separately authored manipulation material if calibration qualifies. No answer wording was changed after this label audit. [Design](../p4-instrument-v3-proposal.md).
