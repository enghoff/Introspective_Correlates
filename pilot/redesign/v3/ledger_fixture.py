"""Known-positive, null and deliberate-corruption controls for the real v3 scorer."""

from copy import deepcopy

from local_ledger import plan, summarize
from stimuli import load_families


def measurement(margin=0, sense=None):
    def view():
        answers = []
        for target, score in ((3, -10 + margin / 2), (4, -10 - margin / 2)):
            answers.append(dict(tokens=[1, 2, target], targets=[target], positions=[1],
                                token_log_probs_nats=[score], answer_log_prob_nats=score))
        return dict(answers=answers, margin_nats=margin)
    cosines = [0.8, 0.6] if sense == 0 else [0.6, 0.8] if sense == 1 else [0.7, 0.7]
    return dict(natural_tokens=[1, 2], probe_index=1, prototype_sha256='a'*64,
                raw_nats=[[margin]*2 for _ in range(2)],
                answers=[[view(), view()], [view(), view()]],
                probe=dict(cosines=cosines, prototype_cosine=0.5,
                           score=(cosines[0]-cosines[1])/0.25, sense=sense))


def controls():
    families = load_families()
    rows = []
    for item in plan(families):
        sense = item['expected']
        row = dict(**item, **measurement(2 if sense == 0 else -2 if sense == 1 else 0, sense))
        if item['kind'] == 'null':
            row['repeat'] = measurement()
        rows.append(row)
    result = summarize(rows, families)
    assert result['passed'] and result['rows'] == 72
    positives = [i for i, row in enumerate(rows) if row['kind'] == 'primary']
    first = positives[0]

    def rejected(broken):
        try:
            return not summarize(broken, families)['passed']
        except (ValueError, KeyError):
            return True

    broken_cases = [rows[1:], [rows[0], *rows]]
    for key, value in (('expected', 1), ('passage', rows[first]['passage']+' Changed cue.'),
                       ('probe_index', 0), ('prototype_sha256', 'b'*64)):
        broken = deepcopy(rows)
        broken[first][key] = value
        broken_cases.append(broken)
    broken = deepcopy(rows)
    broken[first]['answers'][0][0]['answers'][0]['positions'] = [2]
    broken_cases.append(broken)
    # Preserve averaged positive calls while reversing one raw paired contrast
    # in enough pairs to defeat the predeclared 5/6 gate.
    broken = deepcopy(rows)
    for i in positives:
        if broken[i]['expected'] == 0:
            changed = measurement(-3, 0)
            broken[i]['answers'][0][0] = changed['answers'][0][0]
            broken[i]['raw_nats'][0][0] = -3
            changed = measurement(6, 0)
            broken[i]['answers'][0][1] = changed['answers'][0][1]
            broken[i]['raw_nats'][0][1] = 6
    broken_cases.append(broken)
    for broken in broken_cases:
        assert rejected(broken), 'A deliberately corrupted calibration passed'
    null = deepcopy(rows)
    for i in positives:
        null[i].update(measurement())
    assert not summarize(null, families)['passed']
    print(f'V3 scorer: known-positive 72-row ledger passes; null and {len(broken_cases)} corruptions rejected.')


if __name__ == '__main__':
    controls()
