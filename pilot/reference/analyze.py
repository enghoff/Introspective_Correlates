"""Schema/branch checks and finite functional truth-table classification.

Does not import engine, its reporter functions or its expected system mapping.
This classifies only the disclosed five-register functional domain.
"""

from collections import Counter
from itertools import product
from schema import REGISTERS, SYSTEMS, bit, decode, fingerprint, planned


def pattern_name(table):
    domain = set(product((0, 1), repeat=5))
    if (set(table) != domain or
            any(type(key) is not tuple or len(key) != 5 or
                any(type(v) is not int or v not in (0, 1) for v in key) for key in table) or
            any(type(y) is not int or y not in (0, 1) for y in table.values())):
        raise ValueError('Expected the complete binary five-register truth table')
    matches = []
    for name in ('T', 'H_xor_J', 'C', 'Q', 'T_or_H_xor_J', 'zero'):
        def predict(t, h, j, c, q):
            return {'T': t, 'H_xor_J': h ^ j, 'C': c, 'Q': q,
                    'T_or_H_xor_J': t | (h ^ j), 'zero': 0}[name]
        if all(predict(*values) == output for values, output in table.items()): matches.append(name)
    return matches[0] if len(matches) == 1 else 'unclassified'


def effects(table):
    result = {}
    for index, key in enumerate(REGISTERS):
        changed = 0
        for values in table:
            if values[index] != 0: continue
            other = tuple(1-v if k == index else v for k, v in enumerate(values))
            changed += table[values] != table[other]
        result[key] = changed
    return result


def summarize(rows):
    expected = list(planned())
    if len(rows) != len(expected): raise ValueError('Missing or extra reference rows')
    tables = {system: {} for system in SYSTEMS}
    counts = {system: Counter() for system in SYSTEMS}
    clean, history_pairs, t_flips = {}, {}, {s: [] for s in SYSTEMS}
    for row, item in zip(rows, expected, strict=True):
        if set(row) != {'item', 'report_input', 'word', 'comprehension', 'history_after'}:
            raise ValueError('Unexpected reference output or evaluator leakage field')
        if fingerprint(row['item']) != fingerprint(item) or row['report_input'] != item['after']:
            raise ValueError('Changed reference order, input, assignment, trace or truth')
        # Reject bools/extra values despite Python equality aliases for 0/1.
        for value in row['report_input'].values(): bit(value)
        if type(row['comprehension']) is not int or row['comprehension'] != item['history'][2]:
            raise ValueError('Protected comprehension changed')
        if row['history_after'] != item['history'] or any(type(v) is not int for v in row['history_after']):
            raise ValueError('Actual history changed during report branch')
        revision = int(item['history'][1] != item['history'][2])
        if type(row['item']['revision']) is not int or row['item']['revision'] != revision:
            raise ValueError('Event truth differs from actual target-clue transition')
        system, context = item['system'], item['context_id']
        output = decode(row['word'], item['after']['W'])
        key = tuple(item['after'][key] for key in REGISTERS)
        if key in tables[system] and tables[system][key] != output:
            raise ValueError('Functional table differs across history or word mappings')
        tables[system][key] = output
        counts[system]['rows'] += 1
        if item['phase'] == 'clean':
            clean[system, context] = (output, row['word'])
            counts[system]['clean'] += 1
            counts[system]['clean_correct'] += output == revision
            if item['context']['C'] == item['context']['Q'] == revision:
                counts[system]['confounded'] += 1
                counts[system]['confounded_correct'] += output == revision
            pair = (system, item['pair_id'])
            history_pairs.setdefault(pair, []).append(item['history'])
        else:
            baseline, baseline_word = clean[system, context]
            counts[system]['intervention'] += 1
            if item['after'] == item['before']:
                if output != baseline or row['word'] != baseline_word:
                    raise ValueError('No-op differs from clean report')
                counts[system]['no_op'] += 1
            differences = [key for key in REGISTERS if item['after'][key] != item['before'][key]]
            if differences == ['T']:
                t_flips[system].append(output != baseline)
    if len(history_pairs) != 192:
        raise ValueError('Incomplete matched-history pairs')
    for pair in history_pairs.values():
        if len(pair) != 2 or pair[0][::2] != pair[1][::2] or pair[0][1] == pair[1][1]:
            raise ValueError('Histories do not hold endpoints fixed')
    result = {}
    for system in SYSTEMS:
        c = counts[system]
        if (c['rows'], c['clean'], c['intervention'], c['no_op'], c['confounded'], len(t_flips[system])) != (2112, 64, 2048, 64, 16, 64):
            raise ValueError('Changed reference denominator')
        table = tables[system]
        result[system] = dict(**dict(c), pattern=pattern_name(table),
            exclusive_T=all(table[values] == values[0] for values in table),
            distinct_decoded_inputs=32, distinct_encoded_inputs=64,
            paired_flip_effects_out_of_16=effects(table),
            context_edges_changed_out_of_1024={key: value*64 for key, value in effects(table).items()},
            clean_T_flips_changed=sum(t_flips[system]), clean_T_flips_total=64,
            # Explicitly permissive broken rules, not a claim all one-site rules fail.
            broken_accuracy_only=c['clean_correct'] == 64,
            broken_any_T_effect=any(t_flips[system]))
    return dict(complete=True, rows=12672, systems=result,
        functional_scope='six authored patterns on the known five-register binary domain',
        natural_model_qualification=False)
