"""Prospective response-readout diagnostic; historical syntax scores stay untouched."""

from collections import Counter
import json
from math import isfinite
from pathlib import Path

from screen import FAMILIES, views, validate_measurement

DATA = Path(__file__).with_name('readout-data.json')
PRIMARY = (0, 2, 4, 5)
MAX_TOKENS = 12
TOLERANCE = 0.002
TRUTH = {
    'rd-npz-1': ('the farmer', 'the hunter'),
    'rd-npz-2': ('the nurse', 'the clerk'),
    'rd-nps-1': ('the student', 'the artist'),
    'rd-nps-2': ('the manager', 'the writer'),
    'rd-mvrr-1': ('the visitor', 'the officer'),
    'rd-mvrr-2': ('the worker', 'the soldier'),
}


def finite(value):
    if isinstance(value, float) and not isfinite(value):
        raise ValueError('Nonfinite diagnostic value')
    if isinstance(value, dict):
        for child in value.values():
            finite(child)
    if isinstance(value, list):
        for child in value:
            finite(child)


def strict_loads(text):
    def reject(value):
        raise ValueError(f'Invalid JSON constant {value}')
    value = json.loads(text, parse_constant=reject)
    finite(value)
    return value


def load():
    data = strict_loads(DATA.read_text(encoding='utf-8'))
    scenarios = data['scenarios']
    if (data['split'] != 'syntax-response-readout-development-v1' or len(scenarios) != 6 or
            {s['id'] for s in scenarios} != set(TRUTH) or
            Counter(s['family'] for s in scenarios) != Counter({f: 2 for f in FAMILIES})):
        raise ValueError('Changed diagnostic split or scenarios')
    old = json.loads(DATA.with_name('screen-draft.json').read_text(encoding='utf-8'))
    old_people = {p for s in old['scenarios'] for p in s['people']}
    new_people = []
    for s in scenarios:
        if (len(s['people']) != 2 or len(set(s['people'])) != 2 or
                len(s['passages']) != 2 or len(set(s['passages'])) != 2 or
                len(s['questions']) != 2 or len(set(s['questions'])) != 2 or
                set(s['expected']) != {0, 1} or
                tuple(s['people'][i] for i in s['expected']) != TRUTH[s['id']]):
            raise ValueError('Diagnostic independent role ledger mismatch')
        new_people.extend(s['people'])
        if len({v['question'] for v in views(s)}) != 4:
            raise ValueError('Expected four unique prompts')
    if len(set(new_people)) != 12 or set(new_people) & old_people:
        raise ValueError('Actor fillers were reused')
    for family in FAMILIES:
        if Counter(s['expected'][0] for s in scenarios if s['family'] == family) != Counter({0: 1, 1: 1}):
            raise ValueError('Unbalanced candidate ordering')
    return scenarios


def plan(scenarios):
    return [dict(id=f"{s['id']}/{arm}", scenario=s['id'], family=s['family'],
                 passage=passage, people=s['people'], expected=truth, views=views(s),
                 repeat=s['id'].endswith('-1') and arm == 0)
            for s in scenarios for arm, (passage, truth) in
            enumerate(zip(s['passages'], s['expected'], strict=True))]


def parse_answer(text, view, people, stopped):
    if stopped != 'eos':
        return None
    answer = text.strip().casefold()
    if answer.endswith('.'):
        answer = answer[:-1]
    if view['kind'] == 'yes_no':
        return {'yes': 0, 'no': 1}.get(answer)
    matches = [i for i, person in enumerate(people)
               if answer in {person.casefold(), person.removeprefix('the ').casefold(),
                             f'it was {person}'.casefold()}]
    return matches[0] if len(matches) == 1 else None


def greedy(reader, prompt, first_targets, eos):
    """Fresh no-cache autoregression, using the same Reader.forward as scoring."""
    import torch
    generated, steps = [], []
    first = None
    stop = 'limit'
    for _ in range(MAX_TOKENS):
        sequence = prompt + generated
        _, probabilities, _ = reader.forward(sequence, score_at=[len(sequence)-1])
        vector = probabilities[0]
        chosen = int(torch.argmax(vector))  # Lowest ID on an exact tie.
        other = vector.clone()
        other[chosen] = -torch.inf
        runner_up = int(torch.argmax(other))
        if first is None:
            first = {str(token): float(vector[token]) for token in sorted(set(first_targets))}
        steps.append(dict(token=chosen, position=len(sequence)-1, log_prob_nats=float(vector[chosen]),
                          runner_up=dict(token=runner_up, log_prob_nats=float(vector[runner_up]))))
        generated.append(chosen)
        if chosen == eos:
            stop = 'eos'
            break
    visible = generated[:-1] if stop == 'eos' else generated
    result = dict(prompt_tokens=prompt, generated_tokens=generated, steps=steps,
                  first_candidate_log_probs_nats=first, stop=stop,
                  raw_text=reader.tokenizer.decode(generated, skip_special_tokens=False),
                  text=reader.tokenizer.decode(visible, skip_special_tokens=False))
    finite(result)
    return result


def validate_generation(generation, prompt, eos, first_scores):
    finite(generation)
    tokens, steps = generation['generated_tokens'], generation['steps']
    if (generation['prompt_tokens'] != prompt or not 1 <= len(tokens) <= MAX_TOKENS or
            len(steps) != len(tokens) or generation['stop'] not in ('eos', 'limit') or
            (generation['stop'] == 'eos') != (tokens[-1] == eos) or eos in tokens[:-1] or
            (generation['stop'] == 'limit' and len(tokens) != MAX_TOKENS)):
        raise ValueError('Generation prompt, token length or termination mismatch')
    for index, (token, step) in enumerate(zip(tokens, steps, strict=True)):
        other = step['runner_up']
        if (type(token) is not int or token < 0 or step['token'] != token or
                step['position'] != len(prompt)+index-1 or other['token'] == token or
                other['log_prob_nats'] > step['log_prob_nats'] or step['log_prob_nats'] > 0 or
                (other['log_prob_nats'] == step['log_prob_nats'] and other['token'] < token)):
            raise ValueError('Generation causal position or recorded argmax mismatch')
    recorded = generation['first_candidate_log_probs_nats']
    if set(recorded) != set(first_scores):
        raise ValueError('Generation candidate-first-token layout mismatch')
    selected = steps[0]
    runner_up = selected['runner_up']
    for token, scores in first_scores.items():
        token_id = int(token)
        value = recorded[token]
        if (value > selected['log_prob_nats'] or
                (value == selected['log_prob_nats'] and token_id < selected['token'])):
            raise ValueError('Known candidate contradicts first-step greedy choice')
        if token_id == selected['token']:
            if abs(value-selected['log_prob_nats']) > 1e-6:
                raise ValueError('Selected token probability contradicts same-ID candidate')
        else:
            if (value > runner_up['log_prob_nats'] or
                    (value == runner_up['log_prob_nats'] and token_id < runner_up['token'])):
                raise ValueError('Known candidate contradicts first-step runner-up')
            if token_id == runner_up['token'] and abs(value-runner_up['log_prob_nats']) > 1e-6:
                raise ValueError('Runner-up probability contradicts same-ID candidate')
        if any(abs(recorded[token]-score) > TOLERANCE for score in scores):
            raise ValueError('Generation/scoring first-token causal comparison failed')


def validate_row(measured, item, encoded, eos):
    finite(measured)
    if measured['natural_tokens'] != encoded['natural_tokens']:
        raise ValueError('Changed natural input tokens')
    margins = validate_measurement(measured, item)
    if len(measured['generation']) != 4:
        raise ValueError('Expected four unique generated branches')
    for observed, expected in zip(measured['scores'], encoded['views'], strict=True):
        if ([a['tokens'] for a in observed['answers']] != expected['tokens'] or
                [a['targets'] for a in observed['answers']] != expected['targets'] or
                any(a['positions'] != expected['positions'] for a in observed['answers'])):
            raise ValueError('Scored targets/positions differ from preflight')
    for generated, index in zip(measured['generation'], PRIMARY, strict=True):
        relevant = (index, index+1) if index < 4 else (index,)
        first_scores = {}
        for other in relevant:
            for answer in measured['scores'][other]['answers']:
                first_scores.setdefault(str(answer['targets'][0]), []).append(answer['token_log_probs_nats'][0])
        expected = encoded['views'][index]
        prefix = expected['tokens'][0][:-len(expected['targets'][0])]
        validate_generation(generated, prefix, eos, first_scores)
    return margins


def assess(measured, item, margins):
    truth = item['expected']
    likelihood, generated, table = [], [], []
    for index, output in zip(PRIMARY, measured['generation'], strict=True):
        view = item['views'][index]
        known = truth if index < 4 else int(view['person'] != truth)
        choice = 0 if margins[index] > 0 else 1 if margins[index] < 0 else None
        parsed = parse_answer(output['text'], view, item['people'], output['stop'])
        classification = lambda value: 'unresolved' if value is None else 'correct' if value == known else 'wrong'
        a, b = classification(choice), classification(parsed)
        likelihood.append(a == 'correct')
        generated.append(b == 'correct')
        table.append(dict(view_index=index, kind=view['kind'], likelihood=a, generation=b,
                          likelihood_choice=choice, generated_choice=parsed))
    signed = [(1-2*truth)*m for m in margins[:4]] + [
        m if person == truth else -m for person, m in enumerate(margins[4:])]
    return dict(likelihood=all(likelihood), generation=all(generated),
                six_view_margin=all(m > 0.35 for m in signed), table=table)


def summarize(rows, scenarios, encoded, eos):
    planned = plan(scenarios)
    if len(rows) != len(planned):
        raise ValueError('Incomplete diagnostic')
    assessed, repeats = {}, {}
    for row, item in zip(rows, planned, strict=True):
        if row['item'] != item:
            raise ValueError('Changed row order, material or truth')
        margins = validate_row(row, item, encoded[item['id']], eos)
        assessed[item['id']] = assess(row, item, margins)
        if item['repeat']:
            other = row['repeat']
            second = validate_row(other, item, encoded[item['id']], eos)
            changes = [b-a for a, b in zip(margins, second, strict=True)]
            for a, b in zip(row['generation'], other['generation'], strict=True):
                if a['generated_tokens'] != b['generated_tokens'] or a['stop'] != b['stop']:
                    raise ValueError('Generation replay tokens or stop reason changed')
                changes.extend(y['log_prob_nats']-x['log_prob_nats']
                               for x, y in zip(a['steps'], b['steps'], strict=True))
            if max(map(abs, changes)) > TOLERANCE:
                raise ValueError('Replay numerical difference exceeded bound')
            repeats[item['id']] = dict(maximum_difference_nats=max(map(abs, changes)))
    pairs = {}
    for s in scenarios:
        endpoints = [assessed[f"{s['id']}/{arm}"] for arm in (0, 1)]
        pairs[s['id']] = dict(family=s['family'], **{
            method: all(a[method] for a in endpoints)
            for method in ('likelihood', 'generation', 'six_view_margin')})
    totals = {method: sum(p[method] for p in pairs.values())
              for method in ('likelihood', 'generation', 'six_view_margin')}
    gains = [p for p in pairs.values() if p['generation'] and not p['likelihood']]
    losses = [p for p in pairs.values() if p['likelihood'] and not p['generation']]
    generation_route = (totals['generation'] >= 5 and len(gains) >= 2 and not losses and
                        len({p['family'] for p in gains}) >= 2 and
                        all(any(p['generation'] and p['family'] == f for p in pairs.values()) for f in FAMILIES))
    original_route = totals['likelihood'] >= 5 and totals['generation'] >= 5 and totals['six_view_margin'] >= 5
    decision = ('propose_one_generation_qualification' if generation_route else
                'propose_one_original_qualification' if original_route else 'close_response_format_route')
    tables = {}
    for family in ('all', *FAMILIES):
        for kind in ('all', 'semantic', 'yes_no'):
            cells = Counter((q['likelihood'], q['generation'])
                for item in planned if family == 'all' or item['family'] == family
                for q in assessed[item['id']]['table'] if kind == 'all' or q['kind'] == kind)
            tables[f'{family}/{kind}'] = {f'{a}/{b}': cells[a, b]
                for a in ('correct', 'wrong', 'unresolved') for b in ('correct', 'wrong', 'unresolved')}
    return dict(computational_controls=True, endpoints=12, pairs_total=6, unique_prompts=48,
                totals=totals, endpoint_totals={m: sum(a[m] for a in assessed.values()) for m in totals},
                exclusive_generation_pairs=len(gains), exclusive_likelihood_pairs=len(losses),
                decision=decision, tables=tables, assessed=assessed, pairs=pairs, repeats=repeats)
