"""Sparse child-timeout/capture and live/archive identity tests; no reporters."""

import json
from pathlib import Path
import shutil
import sys
import tempfile

from launch import digest, launch
import run_reference as runner


def controls():
    data_root = Path('D:/ic-data').resolve()
    with tempfile.TemporaryDirectory(prefix='reference-execution-fixture-', dir=data_root) as directory:
        base = Path(directory).resolve()
        assert base.parent == data_root  # Bound recursive temporary cleanup.
        success = base/'success'
        program = ("from pathlib import Path; import sys; "
            "p=Path(sys.argv[1]); p.mkdir(); "
            "(p/'manifest.json').write_text('{\"dummy\":true}'); "
            "print('success stdout',flush=True); print('success stderr',file=sys.stderr,flush=True)")
        good = launch([sys.executable, '-c', program, str(success)], success, timeout=5)
        assert good['exit_code'] == 0 and not good['timed_out'] and good['child_reaped']
        assert good['captured_manifest_sha256'] == digest(success/'manifest.json')
        assert 'success stdout' in success.with_suffix('.log').read_text()
        assert 'success stderr' in success.with_suffix('.log').read_text()
        blocked = base/'blocked'
        blocking_program = ("from pathlib import Path; import sys,time; "
            "p=Path(sys.argv[1]); p.mkdir(); "
            "(p/'partial.jsonl').write_text('{\"row\":1}\\n'); "
            "print('partial stdout',flush=True); print('partial stderr',file=sys.stderr,flush=True); time.sleep(30)")
        bad = launch([sys.executable, '-c', blocking_program, str(blocked)], blocked, timeout=1)
        assert bad['timed_out'] and bad['exit_code'] != 0 and bad['child_reaped']
        assert bad['captured_manifest_sha256'] is None
        assert (blocked/'partial.jsonl').read_text() == '{"row":1}\n'
        assert 'partial stdout' in blocked.with_suffix('.log').read_text()
        assert 'partial stderr' in blocked.with_suffix('.log').read_text()
        # launch only records child_reaped after Popen.wait and poll establish a
        # terminal child; it is not inferred from a PID/lock file disappearing.
        # Verify exact live+archived identity without any reference output grid.
        fake_root, artifact = base/'checkout', base/'artifact'
        artifact.mkdir()
        source_hashes = {}
        for relative in runner.SOURCES:
            source = runner.ROOT/relative
            live, archived = fake_root/relative, artifact/'source-snapshot'/relative
            live.parent.mkdir(parents=True, exist_ok=True)
            archived.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, live)
            shutil.copyfile(source, archived)
            source_hashes[relative] = digest(source)
        protocol = fake_root/'docs/causal-reference-v1.md'
        protocol.parent.mkdir(parents=True)
        shutil.copyfile(runner.PROTOCOL, protocol)
        shutil.copyfile(protocol, artifact/'protocol-snapshot.md')
        manifest = dict(source_sha256=source_hashes, protocol_sha256=digest(protocol))
        original_root, original_protocol = runner.ROOT, runner.PROTOCOL
        try:
            runner.ROOT, runner.PROTOCOL = fake_root, protocol
            runner.verify_identity(manifest, artifact)
            for target in (protocol, artifact/'protocol-snapshot.md', artifact/'source-snapshot'/runner.SOURCES[0]):
                saved = target.read_bytes()
                target.write_bytes(saved+b'\nchanged\n')
                try: runner.verify_identity(manifest, artifact)
                except ValueError: pass
                else: raise AssertionError('Live/archive identity corruption accepted')
                finally: target.write_bytes(saved)
        finally:
            runner.ROOT, runner.PROTOCOL = original_root, original_protocol
    print('Reference execution controls: success/digest/stdout+stderr capture, timed-out child killed/reaped with partial data retained, three live/archive identity corruptions rejected. No reporters executed.')


if __name__ == '__main__': controls()
