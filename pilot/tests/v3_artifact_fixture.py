"""Try coordinated denominator corruption against the actual artifact auditor."""

import json
from pathlib import Path
import shutil
import sys

from audit_v3_calibration import audit, sha
from local_ledger import summarize
from stimuli import load_families


def controls(source, destination):
    destination.mkdir(parents=True, exist_ok=False)
    for mode in ('single', 'all'):
        target = destination / mode
        shutil.copytree(source, target)
        rows = [json.loads(line) for line in (target/'events.jsonl').read_text(encoding='utf-8').splitlines()]
        selected = [rows[9]] if mode == 'single' else rows
        for row in selected:
            for measured in [row, *([row['repeat']] if 'repeat' in row else [])]:
                probe = measured['probe']
                probe['prototype_cosine'] -= 0.1
                probe['score'] = (probe['cosines'][0]-probe['cosines'][1]) / ((1-probe['prototype_cosine'])/2)
                probe['sense'] = 0 if probe['score'] > .15 else 1 if probe['score'] < -.15 else None
        (target/'events.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in rows), encoding='utf-8')
        (target/'summary.json').write_text(json.dumps(summarize(rows, load_families())), encoding='utf-8')
        manifest = json.loads((target/'manifest.json').read_text(encoding='utf-8'))
        manifest['events_sha256'] = sha(target/'events.jsonl')
        (target/'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
        try:
            audit(target)
        except AssertionError as error:
            # Verify rejection is specifically vector/denominator inconsistency,
            # rather than a simpler checksum or summary mismatch.
            import traceback
            frame = traceback.extract_tb(error.__traceback__)[-1]
            assert 'expected_cosine' in frame.line, frame
            print(f'Rejected {mode}-row denominator corruption despite recomputed scores, decisions, summary and event hash.')
        else:
            raise AssertionError('Coordinated denominator corruption passed')


if __name__ == '__main__':
    controls(Path(sys.argv[1]), Path(sys.argv[2]))
