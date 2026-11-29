"""Preserve the NaN fault reproduction and exercise the strict audit boundary."""

from copy import deepcopy
import sys

from audit_syntax_finite import SYNTAX, finite_values, strict_loads
sys.path.insert(0, str(SYNTAX))
from fixture import measurement
from screen import load, plan, replay, summarize


def controls():
    scenarios = load()
    rows = []
    for item in plan(scenarios):
        row = dict(item=item, **measurement(item))
        if item['repeat']:
            row['repeat'] = measurement(item)
        rows.append(row)
    finite_values(rows)
    assert summarize(rows, scenarios)['passed']
    rejected = 0
    for value in (float('nan'), float('inf'), -float('inf')):
        for field in ('margin_nats', 'answer_log_prob_nats'):
            broken = deepcopy(rows)
            target = broken[1]['repeat']['scores'][0]
            if field == 'margin_nats':
                target[field] = value
            else:
                target['answers'][0][field] = value
            try:
                finite_values(broken)
            except ValueError:
                rejected += 1
            else:
                raise AssertionError('Nonfinite nested derived score passed')
    legacy = deepcopy(rows)
    legacy[1]['scores'][0]['margin_nats'] = float('nan')
    legacy[1]['scores'][0]['answers'][0]['answer_log_prob_nats'] = float('nan')
    assert summarize(legacy, scenarios)['passed'], 'Historical NaN reproducer changed'
    try:
        finite_values(legacy)
    except ValueError:
        pass
    else:
        raise AssertionError('Strict layer failed to reject the reproduced NaN fault')
    for encoded in ('{"x":NaN}', '{"x":Infinity}', '{"x":-Infinity}', '{"x":1e999}', '{"x":-1e999}'):
        try:
            strict_loads(encoded)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError('Nonfinite JSON numeric input passed')
    # Numerical sentinels exercise exact threshold comparisons independently of
    # the model's normalized-logit fixture. No model output is involved.
    for view_index, field in ((0, 'semantic'), (4, 'yes_no')):
        changed = deepcopy(rows)
        row = changed[4]  # npz-2 arm0: authored truth 1, no replay
        view = row['scores'][view_index]
        for answer, score in zip(view['answers'], (-0.7, -0.35), strict=True):
            answer['token_log_probs_nats'] = [score]
            answer['answer_log_prob_nats'] = score
        view['margin_nats'] = -0.35
        assert not summarize(changed, scenarios)['assessed'][row['item']['id']][field]
    item = rows[0]['item']
    initial = measurement(item, known=False)
    repeated = deepcopy(initial)
    def set_margin(value):
        view = repeated['scores'][0]
        for answer, score in zip(view['answers'], (-value, -2*value), strict=True):
            answer['token_log_probs_nats'] = [score]
            answer['answer_log_prob_nats'] = score
        view['margin_nats'] = value
    set_margin(0.002)
    assert replay(initial, repeated, item)['passed']
    set_margin(0.002001)
    assert not replay(initial, repeated, item)['passed']
    print(f'Legacy NaN fault reproduced; strict audit rejects {rejected} nonfinite cases; positive/reversed-order and threshold/replay boundaries pass.')


if __name__ == '__main__':
    controls()
