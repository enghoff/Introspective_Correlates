"""Frozen v3 ledger layout and score-level analysis without model weights."""

from collections import Counter
from itertools import chain
from math import isfinite

from decision import behavior_score, matched_score
from stimuli import NAMES, COMPANION_NAMES, PHASES, scenario
from truth import planned_truth


REPLAY_TOLERANCE = 0.002


def plan(families):
    known = planned_truth()
    rows = []
    for family in families:
        word = family['word']
        common = {'family': word, 'answers': family['answers']}
        for name in sorted({target for target, _ in (*NAMES, COMPANION_NAMES)}):
            questions = [stem.format(name=name) for stem in family['stems']]
            for index, passage in enumerate(family['neutral']):
                rows.append({**common, 'id': f'{word}/neutral/{name}/{index}', 'kind': 'neutral',
                             'passage': passage, 'questions': questions})
        for phase in PHASES:
            rows.extend(row for row in known if row['family'] == word and row['phase'] == phase
                        and row['kind'] != 'anchor')
            rendered = scenario(family, phase, 0)
            replay = {**common, 'phase': phase, 'passage': rendered['clue_only'],
                      'questions': rendered['questions']}
            key = f'{word}/{phase}/replay'
            rows.extend([{**replay, 'kind': 'replay_reference', 'id': key},
                         {**replay, 'kind': 'replay', 'id': key + '/repeat', 'reference': key}])
        early = scenario(family, 'early', 0)
        rows.append({**common, 'id': f'{word}/cross_phase', 'kind': 'cross_phase', 'phase': 'late',
                     'passage': early['clue_only'], 'questions': early['questions'],
                     'reference': f'{word}/early/replay'})
    if len(rows) != 78 or len({row['id'] for row in rows}) != 78:
        raise ValueError('Expected exactly 78 unique planned score rows')
    return rows


def validate_ledger(events, planned):
    if [event['item'] for event in events] != planned:
        raise ValueError('The recorded ledger differs from the full ordered plan')


def margin_from_tokens(view, natural):
    first, second = view['answers']
    length = len(first['targets'])
    if not length or len(second['targets']) != length or second['targets'] == first['targets']:
        raise ValueError('Expected distinct equal-length candidate tails')
    prefix = first['tokens'][:-length]
    if prefix[:len(natural)] != natural or len(prefix) <= len(natural):
        raise ValueError('Invalid causal question prefix')
    scores = []
    for answer in (first, second):
        logs = answer['token_log_probs_nats']
        positions = list(range(len(prefix) - 1, len(prefix) - 1 + length))
        if (answer['tokens'] != prefix + answer['targets'] or answer['positions'] != positions
                or len(logs) != length or any(not isfinite(value) or value > 0 for value in logs)):
            raise ValueError('Invalid causal candidate token scores')
        scores.append(sum(logs))
        if scores[-1] != answer['answer_log_prob_nats']:
            raise ValueError('Recorded candidate sum differs from raw scores')
    margin = scores[0] - scores[1]
    if margin != view['margin_nats']:
        raise ValueError('Recorded margin differs from raw scores')
    return margin


def probe_from_cosines(probe):
    first, second = probe['cosines']
    separation = 1.0 - probe['prototype_cosine']
    if not all(isfinite(value) for value in (first, second, separation)):
        raise ValueError('Nonfinite probe values')
    difference = first - second
    score = difference / (separation / 2.0) if separation >= 0.002 else None
    sense = None if score is None or abs(score) <= 0.15 else int(score < 0)
    if (difference, score, sense) != (probe['cosine_difference'], probe['score'], probe['sense']):
        raise ValueError('Derived probe fields disagree with raw cosines')
    return score, sense


def replay_matches(initial, repeated, margins, probe_scores):
    indices = lambda event: [[(a['tokens'], a['targets'], a['positions']) for a in view['answers']]
                             for view in chain.from_iterable(event['views'])]
    initial_id, repeated_id = (row['item']['id'] for row in (initial, repeated))
    first, second = (probe_scores[key] for key in (initial_id, repeated_id))
    if first is None or second is None:
        return False
    differences = [a - b for a, b in zip(chain.from_iterable(margins[initial_id]),
                                          chain.from_iterable(margins[repeated_id]), strict=True)]
    return (initial['natural_tokens'] == repeated['natural_tokens']
            and initial['probe_index'] == repeated['probe_index']
            and initial['prototype_sha256'] == repeated['prototype_sha256']
            and indices(initial) == indices(repeated)
            and max(map(abs, [*differences, first - second])) <= REPLAY_TOLERANCE)


def summarize(events, planned, prototype_hashes):
    validate_ledger(events, planned)
    raw, probe_scores, probe_senses, neutral = {}, {}, {}, {}
    by_id = {event['item']['id']: event for event in events}
    for event in events:
        item = event['item']
        row_id = item['id']
        tokens = event['natural_tokens']
        if not tokens or len(event['views']) != 2 or any(len(row) != 2 for row in event['views']):
            raise ValueError('Expected two prompts and two candidate pairs per prompt')
        raw[row_id] = [[margin_from_tokens(view, tokens) for view in row] for row in event['views']]
        if item['kind'] == 'neutral':
            neutral.setdefault((item['family'], tuple(item['questions'])), []).append(raw[row_id])
        else:
            if (event['prototype_sha256'] != prototype_hashes[item['family']]
                    or event['probe_index'] != len(tokens) - 1):
                raise ValueError('Prototype coordinate or extraction position changed')
            probe_scores[row_id], probe_senses[row_id] = probe_from_cosines(event['probe'])

    assessed = {}
    replays = {'replay': [], 'cross_phase': []}
    for event in events:
        item = event['item']
        row_id = item['id']
        if item['kind'] in replays:
            replays[item['kind']].append(replay_matches(by_id[item['reference']], event, raw, probe_scores))
        if item['kind'] not in ('primary', 'companion'):
            continue
        score = behavior_score(raw[row_id], neutral[(item['family'], tuple(item['questions']))])
        behavior, probe = score['sense'], probe_senses[row_id]
        adjusted = score['adjusted_nats']
        opposed = [[stem, variant] for stem, row in enumerate(adjusted) for variant, value in enumerate(row)
                   if (1 - 2 * item['expected']) * value < 0]
        assessed[row_id] = {**score, 'representation': probe, 'joint': behavior if behavior == probe else None,
                            'opposed_adjusted_views': opposed}

    phases = {}
    pair_results = []
    families = sorted(prototype_hashes)
    for phase in PHASES:
        positives = [item for item in planned if item.get('phase') == phase and item['kind'] == 'primary']
        correct = [item for item in positives if assessed[item['id']]['joint'] == item['expected']]
        family_counts = Counter(item['family'] for item in correct)
        sense_counts = Counter(item['expected'] for item in correct)
        phase_pairs = []
        for kind in ('primary', 'companion'):
            pair_rows = [item for item in planned if item.get('phase') == phase and item['kind'] == kind]
            for index in range(0, len(pair_rows), 2):
                zero, one = pair_rows[index:index + 2]
                score = matched_score(raw[zero['id']], raw[one['id']])
                both = assessed[zero['id']]['joint'] == 0 and assessed[one['id']]['joint'] == 1
                same_sign = [[stem, variant] for stem in (0, 1) for variant in (0, 1)
                             if raw[zero['id']][stem][variant] * raw[one['id']][stem][variant] > 0]
                phase_pairs.append({'kind': kind, 'phase': phase, 'family': zero['family'],
                                    'ids': [zero['id'], one['id']], 'both_correct': both,
                                    'same_raw_preference_views': same_sign, **score})
        primary = sum(row['both_correct'] and row['passed'] for row in phase_pairs if row['kind'] == 'primary')
        companion = sum(row['both_correct'] for row in phase_pairs if row['kind'] == 'companion')
        phases[phase] = {'joint_correct': len(correct), 'total': len(positives), 'qualified_pairs': primary,
                         'behavior_correct': sum(assessed[item['id']]['sense'] == item['expected'] for item in positives),
                         'probe_correct': sum(assessed[item['id']]['representation'] == item['expected'] for item in positives),
                         'companion_pairs_correct': companion,
                         'family_correct': {family: family_counts[family] for family in families},
                         'sense_correct': [sense_counts[sense] for sense in (0, 1)],
                         'passed': primary >= 5 and companion >= 2
                         and all(family_counts[family] >= 3 for family in families)}
        pair_results.extend(phase_pairs)
    return {'passed': all(phase['passed'] for phase in phases.values()) and all(chain.from_iterable(replays.values())),
            'phases': phases, 'null': {kind: {'passed': sum(results), 'total': len(results)}
                                      for kind, results in replays.items()},
            'pairs': pair_results, 'assessed': assessed}
