"""Rebuild the v3 decision from raw probabilities, cosines and pinned artifacts."""

from collections import Counter
import hashlib
import json
from math import isfinite, sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
V3 = ROOT / 'pilot/redesign/v3'
sys.path.insert(0, str(V3))
from local_ledger import fingerprint, plan, summarize
from stimuli import DATA, load_families


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def audit(output):
    manifest = json.loads((output/'manifest.json').read_text(encoding='utf-8'))
    profile = manifest['signature']
    families = load_families()
    assert profile['dataset_sha256'] == sha(DATA)
    assert profile['protocol_sha256'] == sha(ROOT/'docs/p4-instrument-v3.md')
    assert profile['planned_ledger_sha256'] == fingerprint(plan(families))
    assert manifest['events_sha256'] == sha(output/'events.jsonl')
    assert manifest['prototypes_sha256'] == sha(output/'prototypes.json')
    for relative, digest in profile['source_sha256'].items():
        current = ROOT/relative
        measured = output/'source-snapshot'/relative
        # Parallel runner integration may move code; verify the exact measured
        # snapshot in that case, never silently compare against updated source.
        assert ((current.is_file() and sha(current) == digest) or
                (measured.is_file() and sha(measured) == digest)), relative
    assert sha(V3/'local_ledger.py') == profile['source_sha256']['pilot/redesign/v3/ledger.py']
    anchors = json.loads((output/'prototypes.json').read_text(encoding='utf-8'))
    for family in families:
        bank = anchors[family['word']]
        expected = [[text for phase in ('early', 'late') for text in family['anchors'][phase][sense]]
                    for sense in (0, 1)]
        assert bank['texts'] == expected
        assert fingerprint(bank['prototypes']) == bank['prototype_sha256']
        for vector in bank['prototypes']:
            assert len(vector) == 896 and all(isfinite(x) for x in vector)
            assert abs(sqrt(sum(x*x for x in vector))-1) < 1e-5
    rows = [json.loads(line) for line in (output/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    ids = {row['id']: row for row in rows}
    terminals = set()
    for row in rows:
        bank = anchors[row['family']]
        expected_cosine = sum(x*y for x, y in zip(*bank['prototypes'], strict=True))
        for measured in [row, *([row['repeat']] if 'repeat' in row else [])]:
            assert measured['prototype_sha256'] == bank['prototype_sha256']
            assert abs(expected_cosine-measured['probe']['prototype_cosine']) < 1e-5
            assert all(isfinite(x) and abs(x) <= 1+1e-5 for x in
                       [*measured['probe']['cosines'], measured['probe']['prototype_cosine']])
        terminals.add(row['natural_tokens'][-1])
        if row['kind'] in ('primary', 'companion') and row['expected'] == 0:
            other = ids[row['pair']+'/1']
            assert Counter(row['natural_tokens']) == Counter(other['natural_tokens'])
            assert row['probe_index'] == other['probe_index']
            for stem_a, stem_b in zip(row['answers'], other['answers'], strict=True):
                for view_a, view_b in zip(stem_a, stem_b, strict=True):
                    assert [a['targets'] for a in view_a['answers']] == [a['targets'] for a in view_b['answers']]
    assert len(terminals) == 1
    rebuilt = summarize(rows, families)
    assert rebuilt == json.loads((output/'summary.json').read_text(encoding='utf-8'))
    return dict(artifact_consistent=True, calibration_passed=rebuilt['passed'], rows=len(rows),
                events_sha256=manifest['events_sha256'], phases=rebuilt['phases'],
                nulls_passed=sum(x['passed'] for x in rebuilt['nulls'].values()),
                cross_phase_passed=sum(x['passed'] for x in rebuilt['cross_phase'].values()))


if __name__ == '__main__':
    print(json.dumps(audit(Path(sys.argv[1])), indent=2))
