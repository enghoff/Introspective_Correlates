"""Bounded launch of capability screen v1-olmo on a rented single-GPU pod, with an external exit record.

Policy (docs/capability-screen-v1-olmo.md): the addendum must carry the frozen status line and the tree must be
clean. One child per attempt, with a 3,660 s backstop over the child's own 3,600 s guard. Attempt 2 exists only
after attempt 1 ended by the guard (exit 75) or the backstop, with the same commit and unchanged sources. The exit
record sits beside the output and binds the console log, the captured manifest digest and the pod environment.
"""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "docs/capability-screen-v1-olmo.md"
CHILD = ROOT / "pilot/screen_olmo/run_screen_olmo.py"
ATTEMPTS = (Path("/workspace/capability-screen-v1-olmo7b"), Path("/workspace/capability-screen-v1-olmo7b-attempt2"))
TIMEOUT = 3660
RESOURCE_EXIT = 75
STATUS = re.compile(r"^\d{1,2} [A-Z][a-z]+ 2026\. \*\*Status: frozen before neural inference\.\*\*", re.M)
MANIFEST_LINE = re.compile(r'"manifest_sha256": "([0-9a-f]{64})"')


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def sources():
    sys.path[:0] = [str(ROOT / "pilot/screen_olmo"), str(ROOT / "pilot/screen"), str(ROOT / "pilot")]
    import run_screen_olmo
    return {p: sha(ROOT / p) for p in (*run_screen_olmo.SOURCES, *run_screen_olmo.INPUTS)}


def exit_path(output):
    return output.with_name(output.name + "-exit.json")


def log_path(output):
    return output.with_name(output.name + ".log")


def commit(root=ROOT):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()


def require_frozen_clean(root=ROOT, protocol=PROTOCOL):
    if not STATUS.search(protocol.read_text(encoding="utf-8")):
        raise SystemExit("addendum is not frozen")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True).strip():
        raise SystemExit("clean tree required")


def attempt_allowed(attempt, attempts, current_commit, current_sources):
    """Attempt 1 needs no prior record; attempt 2 needs a resource-only stop of attempt 1 with unchanged sources."""
    first, second = attempts
    if attempt == 1:
        if exit_path(first).exists() or first.exists() or log_path(first).exists():
            raise SystemExit("attempt 1 already used")
        return
    if exit_path(second).exists() or second.exists() or log_path(second).exists():
        raise SystemExit("attempt 2 already used")
    record = json.loads(exit_path(first).read_text(encoding="utf-8"))
    if not (record.get("exit_code") == RESOURCE_EXIT or record.get("timed_out") is True):
        raise SystemExit("attempt 2 requires a resource-only stop of attempt 1")
    if record.get("commit") != current_commit or record.get("sources_sha256") != current_sources:
        raise SystemExit("attempt 2 requires unchanged commit and sources")
    if sha(log_path(first)) != record.get("console_sha256"):
        raise SystemExit("attempt 1 console changed")


def environment():
    def run(cmd):
        try:
            return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT, timeout=60)
        except (OSError, subprocess.SubprocessError) as error:
            return f"unavailable: {error}"
    gpu = run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,uuid", "--format=csv,noheader"])
    freeze = run([sys.executable, "-m", "pip", "freeze"])
    return {"nvidia_smi": gpu.strip(), "pip_freeze_sha256": hashlib.sha256(freeze.encode()).hexdigest(),
            "pip_freeze": freeze.splitlines(), "python": sys.version}


def launch(output, model_dir, *, command=None, timeout=TIMEOUT, attempts=ATTEMPTS, root=ROOT, protocol=PROTOCOL):
    require_frozen_clean(root, protocol)
    attempt = attempts.index(output) + 1 if output in attempts else None
    if attempt is None:
        raise SystemExit("output name is fixed by the addendum")
    current_commit, current_sources = commit(root), sources()
    attempt_allowed(attempt, attempts, current_commit, current_sources)
    command = command or [sys.executable, "-B", str(CHILD), "--model-dir", str(model_dir), "--output", str(output)]
    env = dict(os.environ, CUBLAS_WORKSPACE_CONFIG=":4096:8", PYTHONHASHSEED="0")
    record = {"attempt": attempt, "commit": current_commit, "sources_sha256": current_sources,
              "launcher_sha256": sha(Path(__file__)), "command": command, "timeout_seconds": timeout,
              "environment": environment(), "started_utc": now()}
    started = time.monotonic()
    with log_path(output).open("xb") as console:
        child = subprocess.Popen(command, stdout=console, stderr=subprocess.STDOUT, cwd=root, env=env,
                                 start_new_session=True)
        record["pid"] = child.pid
        try:
            code, timed_out = child.wait(timeout=timeout), False
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL) if hasattr(os, "killpg") else child.kill()
            code, timed_out = child.wait(), True
    text = log_path(output).read_text(encoding="utf-8", errors="replace")
    found = MANIFEST_LINE.findall(text)
    record.update({"ended_utc": now(), "elapsed_seconds": round(time.monotonic() - started, 3), "exit_code": code,
                   "timed_out": timed_out, "child_reaped": child.returncode is not None,
                   "console_sha256": sha(log_path(output)),
                   "captured_manifest_sha256": found[-1] if found and code == 0 and not timed_out else None})
    with exit_path(output).open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=1)
    print(json.dumps({k: record[k] for k in ("attempt", "exit_code", "timed_out", "elapsed_seconds",
                                              "captured_manifest_sha256")}, indent=1), flush=True)
    return record


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: launch_pod.py <output: one of the fixed attempt paths> <model-dir>")
    launch(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()
