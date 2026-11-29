"""Bounded frozen finite-reference execution and exact raw-artifact audit."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.append(str(ROOT/'pilot'))
from schema import fingerprint, planned, strict_loads
from analyze import summarize
from evaluate import evaluate

PROTOCOL = ROOT/'docs/causal-reference-v1.md'
SOURCES = tuple('pilot/reference/'+name for name in
    ('schema.py', 'engine.py', 'analyze.py', 'evaluate.py', 'fixture.py', 'faults.py', 'run_reference.py',
     'launch.py', 'execution_fixture.py')) + ('pilot/resources.py',)
MAX_SECONDS = 30


def sha(path):
    with path.open('rb') as stream: return hashlib.file_digest(stream, 'sha256').hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def write_json(path, value):
    pending = path.with_suffix('.pending')
    pending.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    pending.replace(path)


def verify_identity(manifest, output):
    if set(manifest['source_sha256']) != set(SOURCES): raise ValueError('Changed required source inventory')
    for relative, digest in manifest['source_sha256'].items():
        if sha(ROOT/relative) != digest or sha(output/'source-snapshot'/relative) != digest:
            raise ValueError('Measured live/snapshot source differs')
    if sha(PROTOCOL) != manifest['protocol_sha256'] or sha(output/'protocol-snapshot.md') != manifest['protocol_sha256']:
        raise ValueError('Measured live/archived protocol differs')


def audit(output, original_digest=None):
    manifest_path = output/'manifest.json'
    if original_digest is not None and sha(manifest_path) != original_digest:
        raise ValueError('Manifest differs from independently retained original')
    manifest = strict_loads(manifest_path.read_text(encoding='utf-8'))
    if manifest['state'] != 'complete': raise ValueError('Reference execution incomplete')
    verify_identity(manifest, output)
    if (fingerprint(list(planned())) != manifest['planned_sha256'] or
            sha(output/'events.jsonl') != manifest['events_sha256']):
        raise ValueError('Changed reference protocol/input/events')
    rows = [strict_loads(line) for line in (output/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    summary = summarize(rows)
    assessment = evaluate(summary)
    if summary != strict_loads((output/'summary.json').read_text(encoding='utf-8')):
        raise ValueError('Reference summary differs from raw reconstruction')
    if assessment != strict_loads((output/'assessment.json').read_text(encoding='utf-8')):
        raise ValueError('Reference assessment differs from raw reconstruction')
    from faults import run_faults
    faults = run_faults(rows)
    if faults != strict_loads((output/'faults.json').read_text(encoding='utf-8')):
        raise ValueError('Fault detections differ from prospective mutations')
    if list(output.rglob('*.pending')): raise ValueError('Incomplete reference write')
    return dict(artifact_consistent=True, trusted_manifest_checked=original_digest is not None,
        rows_checked=len(rows), patterns={key: row['pattern'] for key, row in summary['systems'].items()},
        passed=assessment['passed'] and all(r['detected'] for r in faults.values()),
        fault_cases_detected=sum(r['detected'] for r in faults.values()), natural_model_qualification=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--audit', type=Path)
    parser.add_argument('--manifest-sha256')
    args = parser.parse_args()
    if args.audit:
        print(json.dumps(audit(args.audit, args.manifest_sha256), indent=2))
        return 0
    from fixture import controls
    controls()
    if args.preflight: return 0
    if args.output is None: parser.error('Provide --output, --preflight or --audit')
    if not PROTOCOL.is_file() or git('status', '--porcelain'):
        raise ValueError('Freeze and commit a clean protocol/implementation first')
    import resources
    from engine import execute
    from faults import run_faults
    guard = resources.start_guard()
    start = time.monotonic()
    source_hashes = {relative: sha(ROOT/relative) for relative in SOURCES}
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = dict(state='running', commit=git('rev-parse', 'HEAD'), clean_status='',
        utc=datetime.now(timezone.utc).isoformat(), arguments=sys.argv,
        python=sys.version, platform=platform.platform(), model=None, dependencies='standard_library_only',
        randomness=None, source_sha256=source_hashes, protocol_sha256=sha(PROTOCOL),
        planned_sha256=fingerprint(list(planned())), max_seconds=MAX_SECONDS,
        clean_rows=384, intervention_rows=12288, total_rows=12672)
    write_json(args.output/'manifest.json', manifest)
    shutil.copy2(PROTOCOL, args.output/'protocol-snapshot.md')
    if sha(args.output/'protocol-snapshot.md') != manifest['protocol_sha256']:
        raise ValueError('Protocol changed during capture')
    for relative, digest in source_hashes.items():
        destination = args.output/'source-snapshot'/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT/relative, destination)
        if sha(destination) != digest: raise ValueError('Source changed during capture')
    rows = []
    with (args.output/'events.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for item in planned():
            if time.monotonic()-start >= MAX_SECONDS: raise TimeoutError('Reference 30-second boundary')
            row = execute(item)
            stream.write(json.dumps(row, separators=(',', ':'), allow_nan=False)+'\n')
            stream.flush()
            rows.append(row)
    # Finish safe enumeration even if a functional classification is wrong.
    # Integrity failures abort. Correct detection of a deliberate fault is success.
    summary = summarize(rows)
    assessment = evaluate(summary)
    detected = run_faults(rows)
    if time.monotonic()-start >= MAX_SECONDS: raise TimeoutError('Reference 30-second boundary')
    for name, value in [('summary.json', summary), ('assessment.json', assessment), ('faults.json', detected)]:
        write_json(args.output/name, value)
    manifest.update(state='complete', events_sha256=sha(args.output/'events.jsonl'),
        elapsed_seconds=time.monotonic()-start, resources=guard.read(),
        analysis=f'python pilot/reference/run_reference.py --audit {args.output} --manifest-sha256 ORIGINAL_CAPTURED_DIGEST')
    write_json(args.output/'manifest.json', manifest)
    print(json.dumps(dict(passed=assessment['passed'] and all(r['detected'] for r in detected.values()),
        rows=len(rows), faults_detected=sum(r['detected'] for r in detected.values()),
        original_manifest_sha256=sha(args.output/'manifest.json'), natural_model_qualification=False), indent=2))
    return 0


if __name__ == '__main__': sys.exit(main())
