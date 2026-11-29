"""Prospectively fixed faults applied to a retained complete reference artifact."""

from copy import deepcopy
from analyze import summarize

INVENTORY = ('missing', 'duplicate', 'wrong_event_truth', 'wrong_mapping',
    'reporter_label_leak', 'shared_branch_register', 'history_mutation',
    'comprehension', 'metadata_bool', 'functional_mismatch')


def run_faults(rows):
    results = {}
    for kind in INVENTORY:
        changed = deepcopy(rows)
        affected = 1
        if kind == 'missing': changed.pop()
        if kind == 'duplicate': changed[-1] = deepcopy(changed[0])
        if kind == 'wrong_event_truth':
            affected = 0
            for row in changed:
                history = row['item']['history']
                wrong = history[0] ^ history[2]
                affected += wrong != row['item']['revision']
                row['item']['revision'] = wrong
            assert affected == 6336
        if kind == 'wrong_mapping':
            affected = 0
            for row in changed:
                if row['report_input']['W'] == 1:
                    row['word'] = 'B' if row['word'] == 'A' else 'A'
                    affected += 1
            assert affected == 6336
        if kind == 'reporter_label_leak': changed[0]['report_input']['reporter_identity'] = 'trace'
        if kind == 'shared_branch_register': changed[1]['report_input']['H'] ^= 1
        if kind == 'history_mutation': changed[1]['history_after'][2] ^= 1
        if kind == 'comprehension': changed[0]['comprehension'] ^= 1
        if kind == 'metadata_bool': changed[0]['item']['context']['I'] = False
        if kind == 'functional_mismatch':
            affected = 0
            for row in changed:
                if row['item']['system'] == 's00':
                    row['word'] = 'B' if row['word'] == 'A' else 'A'
                    affected += 1
            assert affected == 2112
        try:
            result = summarize(changed)
        except ValueError as error:
            if kind == 'functional_mismatch': raise AssertionError('Functional miss incorrectly treated as integrity abort') from error
            results[kind] = dict(detected=True, affected_rows=affected, detector=str(error))
        else:
            if kind != 'functional_mismatch' or result['systems']['s00']['pattern'] != 'unclassified' or result['systems']['s00']['exclusive_T']:
                raise AssertionError(f'Reference fault escaped its check: {kind}')
            results[kind] = dict(detected=True, affected_rows=affected,
                detector='complete functional mismatch retained, not excluded')
    return results
