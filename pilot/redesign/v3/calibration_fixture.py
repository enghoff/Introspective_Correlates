"""Known-positive and deliberately broken controls for the full v3 reducer."""

from copy import deepcopy
import json

from decision_fixture import test_crossed_scores
from ledger import plan, summarize
from stimuli import load_families, matched_natural_tokens
from truth import APPROVAL, verified_labels


def known_view(margin):
    natural = [10, 13]
    prefix = natural + [14]
    answers = []
    for target, value in ((20, -3.0 + margin), (21, -3.0)):
        answers.append({'tokens': prefix + [target], 'targets': [target], 'positions': [2],
                        'token_log_probs_nats': [value], 'answer_log_prob_nats': value})
    return {'answers': answers, 'margin_nats': margin}


def known_event(item):
    expected = item.get('expected')
    margin = {0: 2.0, 1: -2.0, None: 0.0}[expected]
    event = {'item': deepcopy(item), 'natural_tokens': [10, 13],
             'views': [[known_view(margin) for _ in range(2)] for _ in range(2)]}
    if item['kind'] != 'neutral':
        cosines = {0: (0.8, 0.7), 1: (0.7, 0.8), None: (0.75, 0.75)}[expected]
        difference = cosines[0] - cosines[1]
        event.update(probe_index=1, prototype_sha256=item['family'],
                     probe={'cosines': cosines, 'prototype_cosine': 0.9,
                            'cosine_difference': difference, 'score': difference / ((1 - 0.9) / 2),
                            'sense': expected})
    return event


def rejects(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError('Corrupt fixture was accepted')


def controls():
    test_crossed_scores()
    assert matched_natural_tokens([2, 3, 5], [3, 2, 5])
    assert not matched_natural_tokens([2, 3, 5], [3, 4, 5])
    labels = json.loads(APPROVAL.read_text(encoding='utf-8'))['labels']
    verified_labels(labels)
    changed = dict(labels)
    first = next(iter(changed))
    changed[first] = 1 - changed[first]
    rejects(lambda: verified_labels(changed))
    families = load_families()
    planned = plan(families)
    hashes = {family['word']: family['word'] for family in families}
    events = [known_event(item) for item in planned]
    result = summarize(events, planned, hashes)
    assert result['passed'] and result['null'] == {'replay': {'passed': 6, 'total': 6},
                                                   'cross_phase': {'passed': 3, 'total': 3}}
    rejects(lambda: summarize(events[1:], planned, hashes))
    rejects(lambda: summarize([events[0], *events], planned, hashes))
    index = next(i for i, item in enumerate(planned) if item['kind'] == 'primary')
    switched = deepcopy(events)
    switched[index]['item']['expected'] = 1
    rejects(lambda: summarize(switched, planned, hashes))
    shifted = deepcopy(events)
    shifted[index]['views'][0][0]['answers'][0]['positions'] = [1]
    rejects(lambda: summarize(shifted, planned, hashes))
    moved_probe = deepcopy(events)
    late = next(i for i, item in enumerate(planned) if item.get('phase') == 'late')
    moved_probe[late]['prototype_sha256'] = 'different prototype'
    rejects(lambda: summarize(moved_probe, planned, hashes))
    disturbed_replay = deepcopy(events)
    replay = next(i for i, item in enumerate(planned) if item['kind'] == 'replay')
    disturbed_replay[replay]['views'][0][0] = known_view(0.03125)
    assert not summarize(disturbed_replay, planned, hashes)['passed']
    degenerate = deepcopy(events)
    degenerate[replay]['probe'].update(prototype_cosine=1.0, score=None, sense=None)
    assert not summarize(degenerate, planned, hashes)['passed']


if __name__ == '__main__':
    controls()
    print('Full calibration controls passed for all 78 planned rows and deliberately broken measurements.')
