"""Frozen-plan syntax capability scoring; no model imports or inference here."""

from collections import Counter
import hashlib
import json
from math import isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / 'screen-draft.json'
FAMILIES = ('NPZ', 'NPS', 'MVRR')
MIN_NATS = 0.35
PAIR_NATS = 0.70
REPLAY_NATS = 0.002
NEUTRAL = 'No passage has been supplied.'
# Independent semantic-role ledger, reconstructed from the reviewed sentences.
TRUTH = {
    'npz-1': ('the pilot', 'the sailor'), 'npz-2': ('the baker', 'the painter'),
    'npz-3': ('the actor', 'the dancer'), 'npz-4': ('the coach', 'the runner'),
    'nps-1': ('the analyst', 'the banker'), 'nps-2': ('the teacher', 'the singer'),
    'nps-3': ('the doctor', 'the lawyer'), 'nps-4': ('the author', 'the editor'),
    'mvrr-1': ('the tourist', 'the guide'), 'mvrr-2': ('the guard', 'the thief'),
    'mvrr-3': ('the chef', 'the waiter'), 'mvrr-4': ('the driver', 'the rider'),
}


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def load():
    data = json.loads(DATA.read_text(encoding='utf-8'))
    scenarios = data['scenarios']
    if data['split'] != 'syntax-capability-calibration-v1' or len(scenarios) != 12:
        raise ValueError('Wrong screen split or number of scenarios')
    if len({s['id'] for s in scenarios}) != 12 or set(TRUTH) != {s['id'] for s in scenarios}:
        raise ValueError('Missing, duplicated or unknown scenario')
    if Counter(s['family'] for s in scenarios) != Counter({f: 4 for f in FAMILIES}):
        raise ValueError('Expected four pairs per construction')
    for scenario in scenarios:
        if (len(scenario['people']) != 2 or len(set(scenario['people'])) != 2 or
                len(set(scenario['passages'])) != 2 or len(scenario['passages']) != 2 or
                len(scenario['questions']) != 2 or set(scenario['expected']) != {0, 1} or
                tuple(scenario['people'][i] for i in scenario['expected']) != TRUTH[scenario['id']]):
            raise ValueError('Authored expected labels disagree with independent role ledger')
    for family in FAMILIES:
        if Counter(s['expected'][0] for s in scenarios if s['family'] == family) != Counter({0: 2, 1: 2}):
            raise ValueError('Candidate order is not balanced within construction')
    return scenarios


def views(scenario):
    people = scenario['people']
    answers = [people, [f'It was {person}.' for person in people]]
    result = []
    for stem, question in enumerate(scenario['questions']):
        for form, pair in enumerate(answers):
            result.append(dict(kind='semantic', stem=stem, form=form, question=question, candidates=pair))
    for person, text in enumerate(people):
        result.append(dict(kind='yes_no', person=person,
            question=f"Does this sentence identify {text} as {scenario['predicate']}? Answer Yes or No.",
            candidates=['Yes', 'No']))
    return result


def plan(scenarios):
    rows = []
    for scenario in scenarios:
        common = dict(scenario=scenario['id'], family=scenario['family'], views=views(scenario))
        rows.append(dict(**common, id=scenario['id']+'/baseline', kind='baseline',
                         passage=NEUTRAL, expected=None, repeat=False))
        for arm, (passage, truth) in enumerate(zip(scenario['passages'], scenario['expected'], strict=True)):
            rows.append(dict(**common, id=f"{scenario['id']}/{arm}", kind='positive', passage=passage,
                             expected=truth, repeat=scenario['id'].endswith('-1') and arm == 0))
    return rows


def validate(rows, scenarios, complete=True):
    expected = plan(scenarios)
    if len(rows) > len(expected) or (complete and len(rows) != len(expected)):
        raise ValueError('Missing or duplicated planned screen row')
    for row, item in zip(rows, expected, strict=False):
        if row.get('item') != item:
            raise ValueError('Changed screen row order, truth, wording or eligibility')


def validate_measurement(measured, item):
    natural = measured['natural_tokens']
    if not natural or len(measured['scores']) != 6:
        raise ValueError('Expected six complete scoring views')
    margins = []
    for planned_view, observed in zip(item['views'], measured['scores'], strict=True):
        if observed['view'] != planned_view or len(observed['answers']) != 2:
            raise ValueError('Changed question or candidate order')
        answers = observed['answers']
        tails = [answer['targets'] for answer in answers]
        length = len(tails[0])
        if not length or len(tails[1]) != length or tails[0] == tails[1]:
            raise ValueError('Expected two distinct equal-length target sequences')
        prefix = answers[0]['tokens'][:-length]
        if len(prefix) <= len(natural) or prefix[:len(natural)] != natural:
            raise ValueError('Natural input differs from question prefix')
        values = []
        for answer in answers:
            scores = answer['token_log_probs_nats']
            if (answer['tokens'] != prefix+answer['targets'] or
                    answer['positions'] != list(range(len(prefix)-1, len(prefix)+length-1)) or
                    len(scores) != length or any(not isfinite(x) or x > 0 for x in scores)):
                raise ValueError('Invalid causal score position or target probability')
            if abs(sum(scores)-answer['answer_log_prob_nats']) > 1e-6:
                raise ValueError('Candidate sum differs from raw token probabilities')
            values.append(sum(scores))
        margin = values[0]-values[1]
        if abs(margin-observed['margin_nats']) > 1e-6:
            raise ValueError('Recorded margin differs from raw probabilities')
        margins.append(margin)
    return margins


def replay(first, second, item):
    a, b = validate_measurement(first, item), validate_measurement(second, item)
    identity = lambda m: [(v['view'], [(a['tokens'], a['targets'], a['positions']) for a in v['answers']])
                          for v in m['scores']]
    differences = [y-x for x, y in zip(a, b, strict=True)]
    return dict(passed=first['natural_tokens'] == second['natural_tokens'] and
                identity(first) == identity(second) and max(map(abs, differences)) <= REPLAY_NATS,
                differences_nats=differences)


def summarize(rows, scenarios):
    validate(rows, scenarios)
    assessed, replays, raw = {}, {}, {}
    for row in rows:
        item = row['item']
        margins = validate_measurement(row, item)
        raw[item['id']] = margins
        if item['repeat']:
            replays[item['id']] = replay(row, row['repeat'], item)
        if item['expected'] is None:
            continue
        truth = item['expected']
        signed_semantic = [(1-2*truth)*x for x in margins[:4]]
        signed_yes_no = [x if person == truth else -x for person, x in enumerate(margins[4:])]
        semantic = all(x > MIN_NATS for x in signed_semantic)
        yes_no = all(x > MIN_NATS for x in signed_yes_no)
        assessed[item['id']] = dict(semantic=semantic, yes_no=yes_no, joint=semantic and yes_no,
            signed_semantic_nats=signed_semantic, signed_yes_no_nats=signed_yes_no,
            semantic_views_correct=sum(x > MIN_NATS for x in signed_semantic),
            yes_no_views_correct=sum(x > MIN_NATS for x in signed_yes_no))
    pairs = {}
    for scenario in scenarios:
        ordered = {truth: f"{scenario['id']}/{arm}" for arm, truth in enumerate(scenario['expected'])}
        zero, one = ordered[0], ordered[1]
        differences = [a-b for a, b in zip(raw[zero][:4], raw[one][:4], strict=True)]
        endpoint_pass = assessed[zero]['joint'] and assessed[one]['joint']
        pairs[scenario['id']] = dict(family=scenario['family'], both_endpoints=endpoint_pass,
            raw_differences_nats=differences,
            qualified=endpoint_pass and min(differences) > PAIR_NATS)
    families = {}
    for family in FAMILIES:
        selected = [r for r in rows if r['item']['family'] == family and r['item']['kind'] == 'positive']
        decisions = [assessed[r['item']['id']] for r in selected]
        families[family] = dict(endpoints=len(selected), pairs=4,
            qualified_pairs=sum(p['qualified'] for p in pairs.values() if p['family'] == family),
            semantic_endpoints=sum(d['semantic'] for d in decisions),
            yes_no_endpoints=sum(d['yes_no'] for d in decisions),
            joint_endpoints=sum(d['joint'] for d in decisions),
            semantic_views_correct=sum(d['semantic_views_correct'] for d in decisions), semantic_views=32,
            yes_no_views_correct=sum(d['yes_no_views_correct'] for d in decisions), yes_no_views=16)
    total = sum(p['qualified'] for p in pairs.values())
    passed = total >= 10 and all(f['qualified_pairs'] >= 3 for f in families.values()) and all(r['passed'] for r in replays.values())
    return dict(passed=passed, rows=len(rows), positive_endpoints=24, pairs_total=12,
                qualified_pairs=total, families=families, assessed=assessed, pairs=pairs, replays=replays)
