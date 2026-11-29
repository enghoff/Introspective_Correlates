"""Model-free controls for the complete native-vector reducer."""

from copy import deepcopy
import math

from native_screen_v2 import eligible, load, metrics, plan, replay_difference, strict_loads, summarize


def fixture(mode='positive'):
    scenarios = load()
    encoded, vectors, rows = {}, {}, []
    for item in plan(scenarios):
        layout = dict(tokens=[4, 5], target_ids=[0, 1], position=1, noun_span=[1, 2], noun_tokens=[5], vocab_size=6)
        encoded[item['id']] = layout
        if mode == 'null' or item['expected'] is None:
            probability = [0.4, 0.4, 0.05, 0.05, 0.05, 0.05]
        else:
            probability = [0.7, 0.1, 0.05, 0.05, 0.05, 0.05]
            if item['expected'] == 1 and mode != 'constant': probability[:2] = probability[1::-1]
        if mode == 'low_mass':
            probability = [p/100 for p in probability[:2]]+[0.248]*4
        vector = [math.log(p) for p in probability]
        vectors[item['id']] = vector
        row = dict(item=item, layout=layout, metrics=metrics(vector, layout['target_ids']))
        if item['repeat']:
            vectors[item['id']+'#repeat'] = list(vector)
            row['repeat'] = dict(layout=deepcopy(layout), metrics=deepcopy(row['metrics']))
        rows.append(row)
    return scenarios, rows, encoded, vectors


def controls():
    scenarios, rows, encoded, vectors = fixture()
    result = summarize(rows, scenarios, encoded, vectors)
    assert result['passed'] and result['qualified_sets'] == 8 and len(result['repeats']) == 4
    assert len(plan(scenarios)) == 28 and sum(i['repeat'] for i in plan(scenarios)) == 4
    for mode in ('null', 'constant', 'low_mass'):
        s, r, e, v = fixture(mode)
        assert summarize(r, s, e, v)['qualified_sets'] == 0
    assert not eligible(0.35, 0.05, 0) and not eligible(-0.35, 0.05, 1)
    assert eligible(0.351, 0.05, 0) and eligible(-0.351, 0.05, 1)
    assert not eligible(1.0, 0.049999, 0)
    for threshold, direction, expected in ((0.35, math.inf, 0), (-0.35, -math.inf, 1)):
        assert eligible(math.nextafter(threshold, direction), 0.05, expected)
        assert not eligible(math.nextafter(threshold, -direction), 0.05, expected)
    assert eligible(1.0, math.nextafter(0.05, math.inf), 0)
    assert not eligible(1.0, math.nextafter(0.05, -math.inf), 0)
    assert replay_difference([0.0], [0.002]) == 0.002  # Numerical sentinel, not a distribution.
    try:
        replay_difference([0.0], [math.nextafter(0.002, math.inf)])
    except ValueError:
        pass
    else:
        raise AssertionError('Immediately above replay tolerance accepted')
    # Actual normalized vectors bracket the threshold at adjacent representable
    # coordinates; exact decimal differences need not be achievable in log space.
    for above in (False, True):
        s, r, e, v = fixture()
        key = r[0]['item']['id']+'#repeat'
        original = v[key]
        changed = list(original)
        changed[2] = original[2]+0.002
        if above: changed[2] = math.nextafter(changed[2], math.inf)
        excess = math.exp(changed[2])-math.exp(original[2])
        for i in (3, 4, 5): changed[i] = math.log(math.exp(original[i])-excess/3)
        v[key] = changed
        r[0]['repeat']['metrics'] = metrics(changed, [0, 1])
        try:
            summarize(r, s, e, v)
        except ValueError:
            assert above
        else:
            assert not above
    for failed, expected in (({'npz-gardener', 'nps-historian'}, True),
                             ({'npz-artisan', 'npz-technician'}, False),
                             ({'npz-gardener', 'nps-historian', 'nps-architect'}, False)):
        s, r, e, v = fixture()
        null = [math.log(p) for p in (.4, .4, .05, .05, .05, .05)]
        for row in r:
            item, key = row['item'], row['item']['id']
            if item['scenario'] in failed:
                v[key] = list(null)
                row['metrics'] = metrics(null, [0, 1])
                if item['repeat']:
                    v[key+'#repeat'] = list(null)
                    row['repeat']['metrics'] = metrics(null, [0, 1])
        assert summarize(r, s, e, v)['passed'] is expected
    changed = deepcopy(vectors)
    for item in plan(scenarios):
        if item['condition'] == 'ambiguous':
            changed[item['id']] = list(reversed(changed[item['id']]))
    changed_rows = deepcopy(rows)
    for row in changed_rows:
        if row['item']['condition'] == 'ambiguous':
            row['metrics'] = metrics(changed[row['item']['id']], row['layout']['target_ids'])
    assert summarize(changed_rows, scenarios, encoded, changed)['passed']
    corruptions = []
    for kind in ('missing', 'duplicate', 'order', 'label', 'position', 'margin', 'vector', 'nan',
                 'positive_logp', 'normalization', 'missing_vector', 'repeat', 'vocab_size'):
        r, v = deepcopy(rows), deepcopy(vectors)
        if kind == 'missing': r.pop()
        if kind == 'duplicate': r.append(deepcopy(r[0]))
        if kind == 'order': r[0], r[1] = r[1], r[0]
        if kind == 'label': r[0]['item']['expected'] = 1
        if kind == 'position': r[0]['layout']['position'] = 2
        if kind == 'margin': r[0]['metrics']['margin_nats'] += 0.1
        if kind == 'vector': v[r[0]['item']['id']][:2] = list(reversed(v[r[0]['item']['id']][:2]))
        if kind == 'nan': r[0]['metrics']['margin_nats'] = float('nan')
        if kind == 'positive_logp': v[r[0]['item']['id']][0] = 0.1
        if kind == 'normalization': v[r[0]['item']['id']] = [x-1 for x in v[r[0]['item']['id']]]
        if kind == 'missing_vector': del v[r[0]['item']['id']]
        if kind == 'repeat': v[r[0]['item']['id']+'#repeat'][:2] = list(reversed(v[r[0]['item']['id']+'#repeat'][:2]))
        if kind == 'vocab_size': v[r[0]['item']['id']] = v[r[0]['item']['id']][:-1]
        corruptions.append((r, v))
    for r, v in corruptions:
        try:
            summarize(r, scenarios, encoded, v)
        except (ValueError, KeyError):
            pass
        else:
            raise AssertionError('Corrupted native result accepted')
    for source in ('{"x":NaN}', '{"x":Infinity}', '{"x":-1e999}'):
        try: strict_loads(source)
        except ValueError: pass
        else: raise AssertionError('Nonfinite native JSON accepted')
    # Explicitly demonstrate the boundary: a fully coherent substituted vector
    # with regenerated metadata has no internal inconsistency to detect. Only
    # an externally trusted original digest or independent replay can identify it.
    coherent_rows, coherent_vectors = deepcopy(rows), deepcopy(vectors)
    key = 'npz-technician/gp'  # An unrepeated row.
    probabilities = [math.exp(v) for v in coherent_vectors[key]]
    probabilities[2] *= 1.1
    total = math.fsum(probabilities)
    coherent_vectors[key] = [math.log(v/total) for v in probabilities]
    next(row for row in coherent_rows if row['item']['id'] == key)['metrics'] = metrics(coherent_vectors[key], [0, 1])
    assert summarize(coherent_rows, scenarios, encoded, coherent_vectors)['passed']
    print('Native v2 reducer: 28 rows/4 repeats, positive/null/constant/low-mass, boundaries and ambiguous invariance pass; thirteen inconsistencies rejected. Coherent replacement is explicitly outside internal authenticity checks.')


if __name__ == '__main__':
    controls()
