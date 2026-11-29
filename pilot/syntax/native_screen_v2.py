"""Unscored native next-token benchmark plan and full-vector reducer."""

from collections import Counter
import hashlib
import json
import math
from pathlib import Path

DATA = Path(__file__).with_name('native-data-v2-draft.json')
FAMILIES = ('NPZ', 'NPS')
FIRST = {'NPZ': 'npz-artisan', 'NPS': 'nps-poet'}
IDS = ('npz-artisan', 'npz-technician', 'npz-merchant', 'npz-gardener',
       'nps-poet', 'nps-inspector', 'nps-architect', 'nps-historian')
MIN_MARGIN = 0.35
MIN_MASS = 0.05
REPLAY_NATS = 0.002


def finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('Nonfinite native benchmark value')
    if isinstance(value, dict):
        for child in value.values(): finite(child)
    elif isinstance(value, list):
        for child in value: finite(child)


def strict_loads(text):
    def reject(value):
        raise ValueError(f'Invalid JSON constant: {value}')
    value = json.loads(text, parse_constant=reject)
    finite(value)
    return value


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def load():
    data = strict_loads(DATA.read_text(encoding='utf-8'))
    scenarios = data['scenarios']
    if (data['split'] != 'native-predictive-syntax-development-v2' or
            tuple(s['id'] for s in scenarios) != IDS or
            Counter(s['family'] for s in scenarios) != Counter(NPZ=4, NPS=4)):
        raise ValueError('Changed native benchmark identity or order')
    texts = []
    for s in scenarios:
        expected = {'id', 'family', 'noun', 'gp', 'non_gp', 'ambiguous'}
        if s['family'] == 'NPZ': expected.add('comma_non_gp')
        if set(s) != expected:
            raise ValueError('Missing or extra native cue condition')
        for condition in ('gp', 'non_gp', 'comma_non_gp', 'ambiguous'):
            if condition in s:
                text = s[condition]
                if not text.endswith(' '+s['noun']) or text != text.strip():
                    raise ValueError('Native prefix must end at the declared noun')
                texts.append(text)
    if len(texts) != 28 or len(set(texts)) != 28:
        raise ValueError('Expected 28 distinct prefixes')
    return scenarios


def plan(scenarios):
    rows = []
    for s in scenarios:
        for condition in ('gp', 'non_gp', 'comma_non_gp', 'ambiguous'):
            if condition not in s: continue
            rows.append(dict(id=s['id']+'/'+condition, scenario=s['id'], family=s['family'],
                condition=condition, text=s[condition], noun=s['noun'],
                candidates=[',' if s['family'] == 'NPZ' else '.', ' was'],
                expected=None if condition == 'ambiguous' else 0 if condition == 'gp' else 1,
                repeat=s['id'] == FIRST[s['family']] and condition in ('gp', 'non_gp')))
    return rows


def preflight(tokenizer, scenarios, vocab_size):
    if type(vocab_size) is not int or vocab_size < 2:
        raise ValueError('Expected the configured model vocabulary size')
    encoded = {}
    for item in plan(scenarios):
        tokens = tokenizer.encode(item['text'], add_special_tokens=False)
        stem = item['text'][:-len(item['noun'])-1]
        before = tokenizer.encode(stem, add_special_tokens=False)
        tail = tokenizer.encode(' '+item['noun'], add_special_tokens=False)
        if not tokens or tokens != before+tail or not tail:
            raise ValueError('Native terminal-noun token boundary changed')
        target_ids = []
        for text in item['candidates']:
            full = tokenizer.encode(item['text']+text, add_special_tokens=False)
            if len(full) != len(tokens)+1 or full[:-1] != tokens:
                raise ValueError('Native candidate must append exactly one token')
            target_ids.append(full[-1])
        if len(set(target_ids)) != 2 or any(not 0 <= t < vocab_size for t in tokens+target_ids):
            raise ValueError('Distinct native candidate token IDs required')
        encoded[item['id']] = dict(tokens=tokens, target_ids=target_ids, position=len(tokens)-1,
            noun_span=[len(before), len(tokens)], noun_tokens=tail, vocab_size=vocab_size)
    return encoded


def metrics(vector, targets):
    if (not vector or len(targets) != 2 or len(set(targets)) != 2 or
            any(type(t) is not int or not 0 <= t < len(vector) for t in targets)):
        raise ValueError('Invalid full-vocabulary targets')
    if any(not math.isfinite(value) or value > 0 for value in vector):
        raise ValueError('Invalid full-vocabulary log probability')
    maximum = max(vector)
    normalization = maximum+math.log(math.fsum(math.exp(v-maximum) for v in vector))
    if abs(normalization) > 1e-5:
        raise ValueError('Full-vocabulary log probabilities are not normalized')
    selected = [vector[t] for t in targets]
    # Lowest token ID wins exact ties; full output remains available to audit.
    top = sorted(range(len(vector)), key=lambda t: (-vector[t], t))[:10]
    return dict(target_log_probs_nats=selected, target_probabilities=[math.exp(v) for v in selected],
                margin_nats=selected[0]-selected[1],
                pair_mass=math.fsum(math.exp(v) for v in selected),
                log_normalization_nats=normalization,
                top=[dict(token=t, log_prob_nats=vector[t]) for t in top])


def eligible(margin, mass, expected):
    return mass >= MIN_MASS and (margin > MIN_MARGIN if expected == 0 else margin < -MIN_MARGIN)


def replay_difference(first, second):
    if len(first) != len(second):
        raise ValueError('Replay vocabulary changed')
    difference = max(abs(a-b) for a, b in zip(first, second, strict=True))
    if difference > REPLAY_NATS:
        raise ValueError('Full-vector replay exceeded bound')
    return difference


def summarize(rows, scenarios, encoded, vectors):
    expected = plan(scenarios)
    if len(rows) != len(expected):
        raise ValueError('Incomplete or duplicated native rows')
    assessed, repeats = {}, {}
    expected_vectors = set()
    for row, item in zip(rows, expected, strict=True):
        if row['item'] != item or row['layout'] != encoded[item['id']]:
            raise ValueError('Changed native cue, truth, tokens or position')
        key = item['id']
        expected_vectors.add(key)
        if len(vectors[key]) != encoded[key]['vocab_size']:
            raise ValueError('Full vector does not match configured model vocabulary')
        actual = metrics(vectors[key], encoded[key]['target_ids'])
        finite(row)
        if row['metrics'] != actual:
            raise ValueError('Native metadata differ from full-vector reconstruction')
        assessed[key] = dict(**actual, eligible=None if item['expected'] is None else
                            eligible(actual['margin_nats'], actual['pair_mass'], item['expected']))
        if item['repeat']:
            repeat_key = key+'#repeat'
            expected_vectors.add(repeat_key)
            other = row['repeat']
            if other['layout'] != encoded[key]:
                raise ValueError('Replay changed native token layout')
            if other['metrics'] != metrics(vectors[repeat_key], encoded[key]['target_ids']):
                raise ValueError('Replay metadata differ from retained full vector')
            difference = replay_difference(vectors[key], vectors[repeat_key])
            repeats[key] = dict(maximum_difference_nats=difference)
    if set(vectors) != expected_vectors:
        raise ValueError('Missing or unplanned full-vocabulary vectors')
    sets = {}
    for scenario in scenarios:
        selected = [d for key, d in assessed.items()
                    if key.startswith(scenario['id']+'/') and d['eligible'] is not None]
        sets[scenario['id']] = dict(family=scenario['family'], clear_rows=len(selected),
                                    qualified=all(d['eligible'] for d in selected))
    families = {f: dict(sets=4, qualified=sum(s['qualified'] for s in sets.values() if s['family'] == f))
                for f in FAMILIES}
    total = sum(s['qualified'] for s in sets.values())
    passed = total >= 6 and all(f['qualified'] >= 3 for f in families.values())
    return dict(passed=passed, outer_rows=28, measurement_calls=32, sets_total=8,
                qualified_sets=total, families=families, sets=sets, assessed=assessed, repeats=repeats,
                decision='draft_one_predictive_patching_benchmark' if passed else 'stop_native_proxy')
