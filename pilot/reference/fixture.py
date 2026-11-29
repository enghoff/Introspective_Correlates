"""Pre-run sparse/analytic controls; never execute the full reference batch."""

from dataclasses import FrozenInstanceError
from itertools import product
from schema import ReportInput, decode, encode, planned, strict_loads
from engine import execute
from analyze import effects, pattern_name


def controls():
    # Independent binary masks specify the known functional tables. This uses
    # neither the reporter dispatch nor reporter functions for expected outputs.
    domain = list(product((0, 1), repeat=5))
    expected = {
        'T': '0'*16+'1'*16,
        'H_xor_J': '0000111111110000'*2,
        'C': '0011'*8,
        'Q': '01'*16,
        'T_or_H_xor_J': '0000111111110000'+'1'*16,
        'zero': '0'*32,
    }
    dependencies = {'T': [16, 0, 0, 0, 0], 'H_xor_J': [0, 16, 16, 0, 0],
        'C': [0, 0, 0, 16, 0], 'Q': [0, 0, 0, 0, 16],
        'T_or_H_xor_J': [8, 8, 8, 0, 0], 'zero': [0, 0, 0, 0, 0]}
    for name, mask in expected.items():
        table = dict(zip(domain, map(int, mask), strict=True))
        assert pattern_name(table) == name
        assert list(effects(table).values()) == dependencies[name]
    unknown = {key: 1-key[0] for key in domain}
    assert pattern_name(unknown) == 'unclassified'
    for table in ({}, {key: False for key in domain}, {key: 2 for key in domain},
                  {key: 0 for key in domain[:-1]}, {'evaluator_identity': 0}):
        try: pattern_name(table)
        except ValueError: pass
        else: raise AssertionError('Classifier boundary/coverage corruption accepted')
    for word in ('C', 0, None):
        try: decode(word, 0)
        except ValueError: pass
        else: raise AssertionError('Invalid reference report decoded')
    for semantic, mapping in product((0, 1), repeat=2):
        assert encode(semantic, mapping) == ('A' if semantic == mapping else 'B')
        assert decode(encode(semantic, mapping), mapping) == semantic
    values = dict(T=0, H=1, J=1, C=0, Q=1, W=0)
    immutable = ReportInput(**values)
    try: immutable.T = 1
    except FrozenInstanceError: pass
    else: raise AssertionError('Reference report input is mutable')
    for bad in (dict(values, truth=0), dict(values, T=True), dict(values, W=-1)):
        try: ReportInput(**bad)
        except (TypeError, ValueError): pass
        else: raise AssertionError('Forbidden reporter input accepted')
    # Only two explicit trace calls, not the planned 12,672-row execution.
    first = next(planned())
    before = execute(first)
    intervention = {**first, 'after': dict(first['after'], T=1), 'phase': 'intervention'}
    after = execute(intervention)
    assert before['word'] == 'A' and after['word'] == 'B'
    assert before['history_after'] == after['history_after'] == [0, 0, 0]
    assert before['comprehension'] == after['comprehension'] == 0
    # Input enumeration only: no report program is called here.
    items = list(planned())
    keys = {(i['system'], i['context_id'], i['phase'], tuple(i['regime'] or ())) for i in items}
    assert len(items) == len(keys) == 12672
    assert sum(i['phase'] == 'clean' for i in items) == 384
    assert sum(i['after'] == i['before'] and i['phase'] == 'intervention' for i in items) == 384
    coverage = set()
    for item in items:
        if item['phase'] != 'clean': continue
        r = item['before']
        coverage.add(tuple(r[key] for key in ('T', 'H', 'J', 'C', 'Q')))
        coverage.add((1-r['T'], r['H'], r['J'], r['C'], r['Q']))
    assert len(coverage) == 32  # Confirms the review's single-site coverage result.
    for source in ('{"x":NaN}', '{"x":1e999}', '{"x":0,"x":1}'):
        try: strict_loads(source)
        except ValueError: pass
        else: raise AssertionError('Malformed reference JSON accepted')
    print('Reference preflight: six independent masks, sparse branch/word/interface controls and complete input-only coverage pass. Full program batch not executed.')


if __name__ == '__main__': controls()
