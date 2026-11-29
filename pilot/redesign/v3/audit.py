"""Audit rendered assignments against independently reviewed semantic patterns."""

from collections import Counter
import json
import re

from local_ledger import fingerprint, plan
from stimuli import load_families


def audit():
    families = load_families()
    rows = plan(families)
    counts = Counter()
    for row in rows:
        if row['expected'] is None:
            continue
        # These mappings were reconstructed independently by the source reviewer.
        # The mapping is deliberately separate from scenario()'s truth parameter.
        index = int(row['pair'].rsplit('/', 1)[1])
        companion = row['kind'] == 'companion'
        cue_order = (1, 0) if companion or index == 1 else (0, 1)
        target = 'Nina' if companion else 'Noah' if index == 1 else 'Maya'
        first, second = re.search(r'The first was assigned to (\w+) and the second to (\w+)\.$',
                                  row['passage']).groups()
        inferred = cue_order[0] if first == target else cue_order[1] if second == target else None
        if inferred != row['expected'] or target != row['target']:
            raise ValueError('Rendered assignment disagrees with independent truth patterns')
        family = next(f for f in families if f['word'] == row['family'])
        cues = family[row['phase']][index]
        if not row['passage'].index(cues[cue_order[0]]) < row['passage'].index(cues[cue_order[1]]):
            raise ValueError('Changed cue order')
        counts[(row['kind'], target, str(cue_order), str(inferred))] += 1
    return dict(planned_rows=len(rows), positive_rows=sum(counts.values()),
                planned_ledger_sha256=fingerprint(rows),
                assignment_cells={'/'.join(key): value for key, value in sorted(counts.items())},
                scope='Assignment reconstruction; source-level semantic review is separately recorded. No model scores.')


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
