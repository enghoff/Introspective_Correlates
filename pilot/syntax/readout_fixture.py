"""Known-answer, null, corruption and real autoregressive-loop controls."""

from copy import deepcopy

from fixture import measurement
from readout import (MAX_TOKENS, PRIMARY, greedy, load, parse_answer, plan, strict_loads,
                     summarize)


def ledger(known=True, generated=True, small_margins=False):
    scenarios, rows, encoded = load(), [], {}
    for item in plan(scenarios):
        measured = measurement(item, known=known is True or (isinstance(known, set) and item['scenario'] in known))
        if small_margins:
            for score in measured['scores']:
                correct_zero = score['margin_nats'] > 0
                values = (-0.35, -0.70) if correct_zero else (-0.70, -0.35)
                for answer, value in zip(score['answers'], values, strict=True):
                    answer['token_log_probs_nats'] = [value]
                    answer['answer_log_prob_nats'] = value
                score['margin_nats'] = values[0]-values[1]
        measured['generation'] = []
        for index in PRIMARY:
            view = item['views'][index]
            truth = item['expected'] if index < 4 else int(view['person'] != item['expected'])
            resolves = generated is True or (isinstance(generated, set) and item['scenario'] in generated)
            text = (item['people'][truth] if index < 4 else ['Yes', 'No'][truth]) if resolves else ''
            first = {}
            for other in ((index, index+1) if index < 4 else (index,)):
                for answer in measured['scores'][other]['answers']:
                    first[str(answer['targets'][0])] = answer['token_log_probs_nats'][0]
            measured['generation'].append(dict(prompt_tokens=[1, 2, 5], generated_tokens=[6, 9],
                steps=[dict(token=token, position=2+i, log_prob_nats=-0.5,
                            runner_up=dict(token=7, log_prob_nats=-1.5))
                       for i, token in enumerate((6, 9))],
                first_candidate_log_probs_nats=first, stop='eos', raw_text=text+'<EOS>', text=text))
        encoded[item['id']] = dict(natural_tokens=measured['natural_tokens'], views=[
            dict(tokens=[a['tokens'] for a in v['answers']], targets=[a['targets'] for a in v['answers']],
                 positions=v['answers'][0]['positions']) for v in measured['scores']])
        row = dict(item=item, **measured)
        if item['repeat']:
            row['repeat'] = deepcopy(measured)
        rows.append(row)
    return scenarios, rows, encoded


def controls():
    scenarios, rows, encoded = ledger()
    result = summarize(rows, scenarios, encoded, 9)
    assert result['decision'] == 'propose_one_original_qualification'
    assert result['totals'] == dict(likelihood=6, generation=6, six_view_margin=6)
    assert result['endpoint_totals'] == dict(likelihood=12, generation=12, six_view_margin=12)
    assert sum(result['tables']['all/all'].values()) == 48
    for kwargs, decision in ((dict(known=False, generated=False), 'close_response_format_route'),
                             (dict(known=False), 'propose_one_generation_qualification'),
                             (dict(generated=False), 'close_response_format_route')):
        s, r, e = ledger(**kwargs)
        assert summarize(r, s, e, 9)['decision'] == decision
    # Known decision boundaries: two gains in one category cannot qualify;
    # gains in two categories may, but one exclusive loss blocks that route.
    ids = [s['id'] for s in scenarios]
    generated_five = set(ids[:5])
    for known_pairs, expected in ((set(ids[2:5]), 'close_response_format_route'),
                                 ({ids[1], ids[3], ids[4]}, 'propose_one_generation_qualification'),
                                 ({ids[1], ids[3], ids[4], ids[5]}, 'close_response_format_route')):
        s, r, e = ledger(known=known_pairs, generated=generated_five)
        assert summarize(r, s, e, 9)['decision'] == expected
    s, r, e = ledger(small_margins=True)
    boundary = summarize(r, s, e, 9)
    assert boundary['totals'] == dict(likelihood=6, generation=6, six_view_margin=0)
    assert boundary['decision'] == 'close_response_format_route'
    single_error = deepcopy(rows)
    single_error[0]['generation'][0]['text'] = single_error[0]['item']['people'][1]
    one = summarize(single_error, scenarios, encoded, 9)
    assert one['endpoint_totals']['generation'] == 11 and one['totals']['generation'] == 5
    constant = deepcopy(rows)
    for row in constant:
        for measured in [row] + ([row['repeat']] if row['item']['repeat'] else []):
            for index, output in zip(PRIMARY, measured['generation'], strict=True):
                output['text'] = row['item']['people'][0] if index < 4 else 'Yes'
    assert summarize(constant, scenarios, encoded, 9)['totals']['generation'] == 0
    view, people = rows[0]['item']['views'][0], rows[0]['item']['people']
    for text in ('the farmer', 'Farmer.', ' IT WAS THE FARMER. '):
        assert parse_answer(text, view, people, 'eos') == 0
    invalid = ('', 'not the farmer', 'It was not the farmer.', 'the farmer and the hunter',
               'the farmer because he did it', '"the farmer"', 'the farmer?', 'the farmer..',
               'It was the farmer. No.', 'the hunter was not the farmer')
    for text in invalid:
        assert parse_answer(text, view, people, 'eos') is None, text
    assert parse_answer('the farmer', view, people, 'limit') is None
    yn = rows[0]['item']['views'][4]
    for text, expected in (('Yes', 0), (' no. ', 1), ('YES.', 0)):
        assert parse_answer(text, yn, people, 'eos') == expected
    for text in ('yes?', 'yes, the farmer', 'not yes', 'Yes. No.', ''):
        assert parse_answer(text, yn, people, 'eos') is None
    corruptions = [rows[:-1], [rows[0], *rows]]
    for field, value in (('expected', 1), ('passage', 'Changed input.')):
        broken = deepcopy(rows)
        broken[0]['item'][field] = value
        corruptions.append(broken)
    for change in ('position', 'prefix', 'top', 'tie', 'first', 'stop', 'missing_eos', 'nan', 'repeat'):
        broken = deepcopy(rows)
        output = broken[0]['generation'][0]
        if change == 'position': output['steps'][0]['position'] += 1
        if change == 'prefix': output['prompt_tokens'][0] = 99
        if change == 'top': output['steps'][0]['runner_up']['log_prob_nats'] = -0.1
        if change == 'tie': output['steps'][0]['runner_up'] = dict(token=5, log_prob_nats=-0.5)
        if change == 'first': output['first_candidate_log_probs_nats']['3'] += 0.003
        if change == 'stop': output['stop'] = 'limit'
        if change == 'missing_eos': output['generated_tokens'][-1] = 8
        if change == 'nan': broken[0]['scores'][0]['margin_nats'] = float('nan')
        if change == 'repeat': broken[0]['repeat']['generation'][0]['steps'][0]['log_prob_nats'] -= 0.003
        corruptions.append(broken)
    for broken in corruptions:
        try:
            summarize(broken, scenarios, encoded, 9)
        except ValueError:
            pass
        else:
            raise AssertionError('Deliberate corruption accepted')
    for source in ('{"x":NaN}', '{"x":Infinity}', '{"x":-1e999}'):
        try:
            strict_loads(source)
        except ValueError:
            pass
        else:
            raise AssertionError('Nonfinite JSON accepted')
    print(f'Readout fixtures: positive/null/decision tables, strict parser and {len(corruptions)} ledger corruptions pass.')


def generation_controls():
    import torch

    class Tokenizer:
        def decode(self, tokens, skip_special_tokens=False):
            return ''.join({0: 'zero', 1: 'one', 2: '<EOS>', 3: 'three'}[t] for t in tokens)

    class Mock:
        tokenizer = Tokenizer()
        def __init__(self, never_end=False, late_eos=False):
            self.calls = []
            self.never_end = never_end
            self.late_eos = late_eos
        def forward(self, tokens, score_at):
            self.calls.append((list(tokens), list(score_at)))
            # First step tie: ID0 must beat ID1. Next step EOS unless capped.
            continue_now = len(tokens) == 2 or self.never_end or (self.late_eos and len(tokens) < MAX_TOKENS+1)
            logits = [2., 2., 0., -1.] if continue_now else [0., 0., 4., -1.]
            return {}, torch.log_softmax(torch.tensor([logits]), -1), {}

    mock = Mock()
    first = greedy(mock, [10, 11], [0, 1], 2)
    second = greedy(mock, [10, 11], [0, 1], 2)
    assert first == second and first['generated_tokens'] == [0, 2]
    assert first['text'] == 'zero' and first['raw_text'] == 'zero<EOS>'
    assert mock.calls == [([10, 11], [1]), ([10, 11, 0], [2])]*2
    capped = Mock(never_end=True)
    output = greedy(capped, [10, 11], [0, 1], 2)
    assert output['stop'] == 'limit' and output['generated_tokens'] == [0]*MAX_TOKENS
    assert all(sequence == [10, 11]+[0]*i and positions == [i+1]
               for i, (sequence, positions) in enumerate(capped.calls))
    late = greedy(Mock(late_eos=True), [10, 11], [0, 1], 2)
    assert len(late['generated_tokens']) == MAX_TOKENS and late['stop'] == 'eos'
    assert parse_answer('Yes', dict(kind='yes_no'), [], output['stop']) is None
    print('Greedy loop: real normalized logits, causal positions, tie rule, EOS, cap and fresh branches pass.')


if __name__ == '__main__':
    controls()
    generation_controls()
