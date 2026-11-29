# Independent v3 source and truth audit

29 November 2026. Reviewer: fresh read-only agent `/root/v3_truth_review`.
Reviewed snapshot: `a3a72ea`, using exact rendering source and all twelve cue pairs supplied by the investigator. No model outputs, weights or confirmation material were supplied. The child context could not access filesystem tools. Its initial attempt explicitly returned no review; the follow-up reviewed the supplied source. It did not execute code, inspect the full repository, anchors, tokenizer or new runner. This is a bounded independent source audit, not protocol approval.

## Question supplied

Independently infer the senses of the exact date, organ and racket cue pairs; reconstruct all 24 primary and 12 companion assignments from `scenario()`; assess query, name, order, nearest-cue and answer shortcuts against the v3 proposal. Flag concrete failures and permissible claims. Keep read-only scope and disclose access limitations. The supplied material included both exact question stems, rendering logic, all cue strings, family sense meanings, counts and the proposal's matching and companion requirements.

## Findings returned

The reviewer found zero assignment exceptions among the 36 described positive passages (24 primary, 12 companion). Binary chance is 50%; this is an authored-text audit, not measured model accuracy or a population estimate. Every first-listed source cue denoted sense 0 and second-listed cue sense 1. Independent reconstructions were:

| Material, in every family and phase | Cue order | Target | Sense-0 ownership | Sense-1 ownership | Passages |
| --- | --- | --- | --- | --- | ---: |
| Primary scenario 0 | 0, 1 | Maya | first Maya, second Noah | first Noah, second Maya | 12 |
| Primary scenario 1 | 1, 0 | Noah | first Maya, second Noah | first Noah, second Maya | 12 |
| Companion scenario 0 | 1, 0 | Nina | first Leo, second Nina | first Nina, second Leo | 12 |

Independently identified cue categories: date early appointment day/clustered fruit and planner day/pitted produce, late reserved Saturday/orchard fruit and deadline/wrinkled fruit; organ early kidney/pipe instrument and stomach/keyed wind instrument, late liver/cathedral instrument and lung/keyboard pipes; racket early tennis frame/pan noise and court racquet/hallway uproar, late ball implement/banging and sports implement/crowd noise. No semantic reversal was found. The orchard and cathedral cues are comparatively loose but distinguish the specified senses in context.

Prioritized findings:

1. Supplied source correctness does not verify the actual rendered artifact or token positions. Compare every stored item against independent truth patterns, reject missing/duplicate items and altered text, and retain artifact fingerprints.
2. Query name and cue order are confounded: 12 passages query Maya with order 0,1; 12 query Noah with order 1,0; 12 query Nina with order 1,0. Each cell balances senses equally. Companions change both names and order, so their contrast cannot isolate an order effect.
3. Companions cover scenario 0 only, half of the twelve family-by-phase-by-scenario contexts. Do not generalize their transfer evidence to scenario 1.
4. Transparent cues permit ordinary sense discrimination and shallow assignment parsing. Success cannot establish introspection; failure would challenge the instrument/task rather than directly falsify introspection.
5. Early/late are textual conditions. Their labels do not establish a temporally measured revision.

Within each pair, target, questions, cue content/order and nearest cue remain fixed while ownership changes. Those individual shortcuts cannot distinguish the two opposing truths: chance is 50% across the pair. Target ownership is first in 18/36 passages and second in 18/36. The source preserves word multisets; token multisets and extraction equality were not independently verified by this review.

Strongest warranted inference: a prespecified pass supports sensitivity to explicit referential assignment in three lexical families, with limited combined name-and-order transfer on scenario-0 contexts. It does not support causal tracking of revision, historical persistence or introspection.

## Investigator response

Accepted all limitations. Added `audit.py` to reconstruct rendered ownership from the reviewer's independently derived patterns; tokenizer preflight checks actual token multisets, positions and common terminal token ID. Ledger validation rejects changed row text, truth, order, omissions and duplicates. Preserve the exact canonical ledger fingerprint before inference. Keep the planned 12 companions and describe them as a combined transfer check. Do not add material or optimize cues after scores. The new scoring/runner implementation has model-free corruption fixtures but has not received independent code review; that remains an explicit limitation of this development calibration. Confirmation remains gated on a fresh independent protocol and instrument review.
