"""Model-free behavior decisions for the proposed crossed lexical readout."""

from math import isfinite
from statistics import median


MIN_SHIFT_NATS = 0.35
MIN_PAIRED_DIFFERENCE_NATS = 0.70


def views(values):
    """Validate a margin matrix indexed by question stem, then answer phrasing."""
    if len(values) != 2 or any(len(stem) != 2 for stem in values):
        raise ValueError("Expected two answer phrasings for each of two question stems")
    if any(not isfinite(value) for stem in values for value in stem):
        raise ValueError("Expected finite log-odds margins")
    return values


def behavior_score(raw, neutral):
    """Return corrected margins and sense, preserving raw scores at the caller."""
    views(raw)
    if len(neutral) != 3:
        raise ValueError("Expected three frozen neutral contexts")
    for rendering in neutral:
        views(rendering)
    adjusted = [
        [value - median(rendering[stem][phrasing] for rendering in neutral)
         for phrasing, value in enumerate(row)]
        for stem, row in enumerate(raw)
    ]
    stem_means = [sum(row) / len(row) for row in adjusted]
    sense = None
    if min(stem_means) > MIN_SHIFT_NATS:
        sense = 0
    elif max(stem_means) < -MIN_SHIFT_NATS:
        sense = 1
    return {"adjusted_nats": adjusted, "stem_means_nats": stem_means, "sense": sense}


def matched_score(sense_zero_raw, sense_one_raw):
    """Score the paired raw shift with evaluator-ordered known-sense arms."""
    differences = [
        [zero - one for zero, one in zip(zero_stem, one_stem, strict=True)]
        for zero_stem, one_stem in zip(views(sense_zero_raw), views(sense_one_raw), strict=True)
    ]
    return {
        "raw_difference_nats": differences,
        "passed": all(value > MIN_PAIRED_DIFFERENCE_NATS for row in differences for value in row),
    }
