"""Capture a bounded reference child, partial data, terminal status and digest."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MAX_SECONDS = 30


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def launch(command, output, timeout=MAX_SECONDS, *, before_spawn=None):
    if output.exists(): raise ValueError('Refuse existing reference output')
    log, terminal = output.with_suffix('.log'), output.with_name(output.name+'-exit.json')
    if log.exists() or terminal.exists(): raise ValueError('Refuse existing launch records')
    started_utc = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    timed_out = False
    with log.open('x', encoding='utf-8') as stream:
        # A caller may enforce fresh readiness after all potentially blocking
        # pre-launch IO. No IO is performed between this check and Popen.
        pre_spawn = before_spawn() if before_spawn is not None else None
        child = subprocess.Popen(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        try:
            code = child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            child.kill()
            code = child.wait(timeout=5)
    manifest = output/'manifest.json'
    record = dict(command=command, pid=child.pid, started_utc=started_utc,
        ended_utc=datetime.now(timezone.utc).isoformat(), elapsed_seconds=time.monotonic()-start,
        timeout_seconds=timeout, timed_out=timed_out, exit_code=code,
        child_reaped=child.poll() is not None, console_sha256=digest(log),
        captured_manifest_sha256=digest(manifest) if manifest.is_file() else None,
        launcher_sha256=digest(Path(__file__)))
    if pre_spawn is not None:
        record['pre_spawn'] = pre_spawn
    terminal.write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    command = [sys.executable, str(HERE/'run_reference.py'), '--output', str(args.output.resolve())]
    record = launch(command, args.output.resolve())
    print(json.dumps(record, indent=2), flush=True)
    return 76 if record['timed_out'] else record['exit_code']


if __name__ == '__main__': sys.exit(main())
