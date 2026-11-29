# Independent v3 scoring-specification review

29 November 2026. Fresh reviewer `/root/v3_scoring_review` received a self-contained specification of snapshot `14aba16`, the actual scorer's validation logic, frozen thresholds, runner behavior and synthetic controls. No outputs, weights, confirmation material or filesystem artifacts were supplied. This is an independent specification critique, not an executed code audit or protocol approval.

## Question and material

Identify validity-critical arithmetic, pairing, extraction or integrity defects and propose concrete corruption tests in at most 500 words. Supplied the complete row counts/order, four-view behavior rule, pooled prototype equation/order, primary and companion gates, replay/cross-phase comparisons, metadata/target/probe reconstruction logic, atomic resume rules, manifest fields and eight corruption controls. Disclosed name/order confounding, scenario-0 companion scope and shallow assignment parsing. A follow-up supplied the artifact auditor's exact vector-norm, fingerprint and prototype-cosine binding operations.

## Findings returned

1. A scorer that accepts the stored prototype cosine without deriving it from the actual saved vectors could amplify scores through a changed denominator while retaining a fingerprint. Corrupt one row's prototype cosine and then all rows' values, recompute saved scores/senses and preserve fingerprints; both should fail against independently validated vectors. Check finite values, cosine bounds, vector norms and separation. This was conditional: the supplied initial summary did not establish the absence of such checks.
2. Corrupting extraction-index metadata does not test a runner that extracts the wrong tensor while recording the expected index. Exercise the actual hook with an independent activation oracle; deliberately change actual layer and tensor position while preserving normal metadata. Failure to detect them would expose limited control sensitivity.
3. Shared surface strategies can satisfy both readouts. Name/order confounding limits interpretation. Fresh factorial material and additional companions would be needed before claiming invariance beyond this narrow authored calibration.

The reviewer found no demonstrated fatal arithmetic or pairing defect in the supplied summary. It explicitly withheld blanket acceptance and conditioned qualification on integrity checks and the actual result. The final response did not acknowledge the follow-up auditor detail, so it must not be treated as approving that implementation.

## Investigator response

Accepted the limits. The separate `audit_v3_calibration.py`, written while inference runs, binds every recorded prototype cosine to the dot product of persisted, hash-validated unit vectors and reconstructs the decision from raw probabilities and cosines. It also verifies all measured-source, data, protocol and output fingerprints. Keep this artifact-consistency audit distinct from scientific qualification.

Added and executed `v3_capture_fixture.py` after launch, before reading any calibration result. It uses the actual `Reader.forward` hook path on a 24-block synthetic backbone with an analytically known block-20 terminal input. The intended capture matched `[219, 212]`; extracting the previous token or block 19 did not match; all temporary hooks were removed. This directly exercises tensor selection rather than changing index metadata. The fixture supplements the existing controls; it changes no frozen thresholds, stimuli, measured source or eligibility rules. It cannot validate the semantic meaning of any captured state.

The existing companion and shortcut limitations remain in the frozen protocol. Do not expand calibration claims after observing its results. Query activations are not persisted, so the artifact audit verifies score arithmetic but cannot independently recompute query-to-prototype cosines from saved hidden vectors. A fresh code-level review is still required before any confirmatory use.

Post-run verification: `v3_artifact_fixture.py` made separate copies of the completed raw artifacts and changed a prototype cosine in one row, then in all rows and repeats. It recomputed scores/senses, saved summary and event hash while retaining prototype fingerprints. Both copies failed the actual auditor specifically where the denominator is compared to the persisted prototype dot product. The original run was unchanged. This addresses the reviewer's conditional integrity concern in the audited pipeline; it does not establish semantic measurement validity.
