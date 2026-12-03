# Ambiguity-family registry v1

1 December 2026. **Status: rules fixed before assignment.** The builder `pilot/registry/build_registry.py` is committed together with this document before it is first run. Its output, `pilot/registry/family-registry-v1.json`, is committed separately afterwards. This registry implements the requirement in the [report-route reassessment](report-route-reassessment-v1.md) and AGENTS.md: development, calibration and confirmation material stay separate by ambiguity family.

## Unit

The unit is an **ambiguity family**. A family is a lemma together with its inflected forms, its two registered senses and the sense relation between them. Everything authored for a family belongs to that family's split and never crosses to another split:

- passages;
- glosses and paraphrases;
- comprehension items;
- matched pairs;
- histories.

## Candidates and exclusions

The builder lists 76 candidate noun homonyms (64, then 12 added after the first run stopped) with two senses each. Every candidate's two senses are distinct and common, and each names a concrete or everyday referent that a short gloss can state. The candidates and their senses are written in the builder before any exposure check. Two kinds of exclusion follow, both fixed in the builder:

- **Rule exclusions** (13 words). These are words whose ambiguous form is mainly read as an adjective or verb (*lighter*, *hide*, *fair*, *current*, *net*), a plural-only form (*arms*), a regional sense (*jumper*), or senses that are close metaphorical extensions or rare (*star*, *wave*, *bug*, *stamp*, *case*, *suit*).
- **Exposure exclusions.** A candidate is excluded if it occurs as a whole word, singular or plural, anywhere in prior authored material or authoring code under `pilot/`, whether as a target or incidentally. This is deliberately conservative. A word that appeared incidentally, such as *pen* in a gate-3 sentence, is treated as exposed.

The 14 words that earlier screens used as ambiguity targets are recorded as **screen-only** and are never assigned to calibration, confirmation or replication. They are bank, bark, bass, bat, club, crane, date, fixture, mole, organ, pitcher, racket, seal and spring.

## Assignment

The eligible families are shuffled with the fixed seed 20261201 and assigned in order:

| Split | Families | Use |
|---|---|---|
| Development screen | 16 | The graded-contrast qualification and other development screens |
| Calibration | 14 | Calibrating readouts and instruments for the main study, under frozen protocols only |
| Confirmation | 14 | The main study's confirmatory evaluation, once |
| Replication reserve | the rest | Sealed until a replication protocol exists |

If fewer than 44 families are eligible, the builder stops, and the registry is revised by a recorded decision before any assignment. The investigator does not choose which family goes where.

**First run, recorded.** The first run (builder at `8ee13d4`) stopped with 43 eligible families, one short of 44, and produced no assignment. Twelve more candidates meeting the same criteria were added to the builder: boxer, bowler, poker, sage, vessel, volume, yarn, mould, bluff, tablet, page and sentence. The builder was then committed again and rerun. Only the eligible count was known at that point. No split, and no list of which words were exposed, had been seen.

## Access and sealing

- **Development screen.** Material is authored and inspected freely. Outcomes may inform later designs. These families never move to another split.
- **Calibration.** Passages are authored only under a frozen calibration protocol. Outputs are inspected only as that protocol specifies. Calibration is not an adaptive screening pool. A calibration that fails, or whose instrument is then changed, retires its families to development. They are not rerun under a changed instrument.
- **Confirmation.** Passages are authored only after the confirmation protocol is frozen and reviewed. The authored material is hashed and committed, which seals it, before any model sees it. No model is run on confirmation families before the confirmatory run. The run reads them once, under the frozen protocol. The investigator knows which words belong to confirmation, because that is needed to avoid them, but authors and inspects nothing else for them beforehand.
- **Replication reserve.** Sealed in the same way until a replication protocol exists.
- **Accidental exposure** of a calibration, confirmation or reserve family retires that family to development, and the retirement is recorded in [decisions.md](decisions.md). Such exposures include model output on it, use in development, or quoting its passages in a review prompt. A retired family is not replaced by choosing another word. Any replacement comes from the reserve, in shuffled order.
- **Templates.** Generic prompt scaffolding may be shared across splits, for example "Here is the start of a passage". Family-specific passages and glosses may not be shared. Each protocol records the templates it uses.

## Changes

The registry changes only by a recorded decision. Families may be retired toward development, never moved from development toward calibration or confirmation.

**Retirements.** The builder's output file is not edited; retirements are listed here and in [decisions.md](decisions.md).

| Date | Family | From | Reason |
|---|---|---|---|
| 4 December 2026 | mint | Calibration | Incidental whole word ("mints") in a sprint Phase 1 gum donor that the 32B read |
| 4 December 2026 | boxer | Calibration | Incidental whole word in a sprint Phase 1 punch anchor that the 32B read |
| 4 December 2026 | page | Replication reserve | Incidental whole word in a sprint Phase 1 pad anchor that the 32B read |

Calibration now has 12 families. Any replacement comes from the reserve in its shuffled order, when a calibration protocol needs one.
