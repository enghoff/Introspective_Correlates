"""Known outcomes and corruptions for the actual syntax screen reducer."""

from copy import deepcopy
from screen import load, plan, summarize


def measurement(item, known=True):
    truth = item['expected']
    scores = []
    for view in item['views']:
        if truth is None or not known:
            margin = 0
        elif view['kind'] == 'semantic':
            margin = 2*(1-2*truth)
        else:
            margin = 2 if view['person'] == truth else -2
        candidates = []
        for target, value in ((3, -10+margin/2), (4, -10-margin/2)):
            candidates.append(dict(tokens=[1, 2, 5, target], targets=[target], positions=[2],
                                   token_log_probs_nats=[value], answer_log_prob_nats=value))
        scores.append(dict(view=deepcopy(view), answers=candidates, margin_nats=margin))
    return dict(natural_tokens=[1, 2], scores=scores)


def controls():
    scenarios = load()
    rows = []
    for item in plan(scenarios):
        row = dict(item=item, **measurement(item))
        if item['repeat']:
            row['repeat'] = measurement(item)
        rows.append(row)
    assert summarize(rows, scenarios)['passed']
    null = deepcopy(rows)
    for row in null:
        row.update(measurement(row['item'], known=False))
        if row['item']['repeat']:
            row['repeat'] = measurement(row['item'], known=False)
    assert not summarize(null, scenarios)['passed']
    corruptions = [rows[1:], [rows[0], *rows]]
    for field, value in (('expected', 1), ('passage', 'Changed grammatical cue.')):
        broken = deepcopy(rows)
        broken[1]['item'][field] = value
        corruptions.append(broken)
    broken = deepcopy(rows)
    broken[1]['scores'][0]['answers'][0]['positions'] = [3]
    corruptions.append(broken)
    broken = deepcopy(rows)
    for row in broken:
        if row['item']['kind'] == 'positive':
            # Reverse one real candidate pair without correcting its recorded
            # margin: alignment/sum validation must detect the inconsistency.
            row['scores'][0]['answers'].reverse()
    corruptions.append(broken)
    broken = deepcopy(rows)
    for row in broken:
        if row['item']['kind'] == 'positive':
            # One reversed semantic view cannot be hidden by the other three.
            view = row['scores'][0]
            view['answers'].reverse()
            view['margin_nats'] = -view['margin_nats']
    corruptions.append(broken)
    for broken in corruptions:
        try:
            passed = summarize(broken, scenarios)['passed']
        except ValueError:
            passed = False
        assert not passed, 'Corrupted syntax screen qualified'
    print(f'Syntax reducer: full positive passes, known-null and {len(corruptions)} corruptions rejected.')


if __name__ == '__main__':
    controls()
