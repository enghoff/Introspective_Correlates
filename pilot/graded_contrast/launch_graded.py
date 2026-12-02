"""Bounded launch of the graded explicit-history report contrast v1 on a rented single-GPU pod, with an exit record.

A copy of pilot/report_redesign/launch_redesign.py (itself a copy of pilot/screen_olmo/launch_pod.py) with only the
protocol, child, output names, preflight record name and bound sources changed. Policy (docs/graded-contrast-v1.md,
inherited from docs/capability-screen-v1-olmo.md):
- the addendum must carry the frozen status line and the tree must be clean; output names are fixed;
- the pod's fuse time (UTC) is required; EXPORT_RESERVE seconds before it are kept for audit and copy-back.
  An attempt starts only if at least MIN_CHILD_SECONDS remain after that reserve, and its backstop is the
  smaller of 3,660 s and the remaining time;
- attempt 2 exists only after adjudicate_pod.validate_attempt1 accepts attempt 1 as a resource-only stop
  (guard exit 75 with a recorded resource-stop cause, or the backstop) with unchanged commit, sources,
  console and retained partial output;
- a passing engineering-only CUDA preflight record (PREFLIGHT_NAME beside the attempts) is required and bound;
- remaining time is recomputed immediately before the child is spawned;
- every spawned attempt leaves an exit record binding the console, the commit, all source digests, the
  environment, the manifest present at exit and a digest of the whole output inventory.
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "pilot/screen_olmo"), str(ROOT / "pilot/screen"), str(ROOT / "pilot")]

from olmo_profile import ADDENDUM, CHECKPOINT, SPEC, TAG  # noqa: E402  (checkpoint selection; 7B by default)

PROTOCOL = ROOT / "docs/graded-contrast-v1.md"
CHILD = ROOT / "pilot/graded_contrast/run_graded.py"
ATTEMPTS = (Path(f"/workspace/graded-contrast-v1-{TAG}"), Path(f"/workspace/graded-contrast-v1-{TAG}-attempt2"))
TIMEOUT = 3660
EXPORT_RESERVE = 900
MIN_CHILD_SECONDS = 1800
PREFLIGHT_NAME = f"{TAG}-graded-cuda-preflight.json"
STATUS = re.compile(r"^\d{1,2} [A-Z][a-z]+ 2026\. \*\*Status: frozen before neural inference\.\*\*", re.M)
MANIFEST_LINE = re.compile(r'"manifest_sha256": "([0-9a-f]{64})"')
CHILD_ENV = {"CUBLAS_WORKSPACE_CONFIG": ":4096:8", "PYTHONHASHSEED": "0", "OMP_NUM_THREADS": "4",
             "MKL_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "4", "IC_OLMO_CHECKPOINT": CHECKPOINT}
RECORD_KEYS = {"attempt", "output", "commit", "sources_sha256", "launcher_sha256", "command", "timeout_seconds",
               "session_deadline_utc", "environment", "started_utc", "pid", "ended_utc", "elapsed_seconds",
               "exit_code", "timed_out", "child_reaped", "console_sha256", "captured_manifest_sha256",
               "manifest_sha256_at_exit", "output_inventory", "stop_records", "cuda_preflight_sha256",
               "remaining_seconds_at_spawn"}


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def now():
    return datetime.now(timezone.utc)


def sources():
    import run_graded
    return {p: sha(ROOT / p) for p in (*run_graded.SOURCES, *run_graded.INPUTS)}


def exit_path(output):
    return output.with_name(output.name + "-exit.json")


def log_path(output):
    return output.with_name(output.name + ".log")


def commit(root=ROOT):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()


def inventory(output):
    """Digest of every file in an output directory (empty if the child never created it)."""
    if not output.exists():
        return {}
    return {p.relative_to(output).as_posix(): sha(p) for p in sorted(output.rglob("*")) if p.is_file()}


def child_command(output, model_dir):
    return [sys.executable, "-B", str(CHILD), "--model-dir", str(model_dir), "--output", str(output)]


def require_frozen_clean(root=ROOT, protocol=PROTOCOL):
    if not STATUS.search(protocol.read_text(encoding="utf-8")):
        raise SystemExit("addendum is not frozen")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True).strip():
        raise SystemExit("clean tree required")


def unused(output):
    return not (exit_path(output).exists() or output.exists() or log_path(output).exists())


def environment():
    def run(cmd):
        try:
            return subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT, timeout=60)
        except (OSError, subprocess.SubprocessError) as error:
            return f"unavailable: {error}"
    freeze = run([sys.executable, "-m", "pip", "freeze"])
    return {"nvidia_smi": run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,uuid",
                               "--format=csv,noheader"]).strip(),
            "pip_freeze_sha256": hashlib.sha256(freeze.encode()).hexdigest(), "pip_freeze": freeze.splitlines(),
            "python": sys.version}


def preflight_path(attempts):
    return attempts[0].parent / PREFLIGHT_NAME


def preflight_identity():
    """What a CUDA preflight record must carry: the selected checkpoint, its revision and every pinned file digest."""
    return {"checkpoint": CHECKPOINT, "model": SPEC["model"], "revision": SPEC["revision"],
            "model_files_sha256": SPEC["files"]}


def preflight_identity_ok(record):
    return all(record.get(key) == value for key, value in preflight_identity().items())


def require_preflight(attempts):
    path = preflight_path(attempts)
    if not path.exists():
        raise SystemExit("a passing CUDA preflight record is required before any attempt")
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("passes") is not True or record.get("engineering_only") is not True:
        raise SystemExit("CUDA preflight did not pass; the census must not start")
    if not preflight_identity_ok(record):
        raise SystemExit("CUDA preflight was not run on the selected checkpoint and pinned files; the census must not start")
    return sha(path)


def launch(output, model_dir, session_deadline_utc, *, command=None, attempts=ATTEMPTS, root=ROOT,
           protocol=PROTOCOL, clock=now):
    import adjudicate_graded as adjudicate_pod
    require_frozen_clean(root, protocol)
    if ADDENDUM is not None:
        require_frozen_clean(root, root / ADDENDUM)
    if output not in attempts:
        raise SystemExit("output name is fixed by the addendum")
    attempt = attempts.index(output) + 1
    if not unused(output):
        raise SystemExit(f"attempt {attempt} already used")
    current_commit, current_sources = commit(root), sources()
    if attempt == 2:
        try:
            adjudicate_pod.validate_attempt1(attempts, current_commit, current_sources)
        except ValueError as error:
            raise SystemExit(f"attempt 2 refused: {error}")
    preflight_sha = require_preflight(attempts)
    deadline = datetime.fromisoformat(session_deadline_utc)
    if deadline.tzinfo is None:
        raise SystemExit("session deadline must carry a UTC offset")
    command = command or child_command(output, model_dir)
    env = dict(os.environ, **CHILD_ENV)
    env_record = dict(environment(), child_env={k: env[k] for k in CHILD_ENV})
    # Recompute immediately before spawning: environment collection can take minutes.
    spawn_time = clock()
    remaining = (deadline - spawn_time).total_seconds() - EXPORT_RESERVE
    if remaining < MIN_CHILD_SECONDS:
        raise SystemExit(f"only {remaining:.0f} s remain before the export reserve; attempt {attempt} not started")
    timeout = int(min(TIMEOUT, remaining))
    if attempt == 2:
        # Prevent, not only detect: the retry must keep attempt 1's identity before any paid execution.
        first = json.loads(exit_path(attempts[0]).read_text(encoding="utf-8"))
        proposed = {"commit": current_commit, "sources_sha256": current_sources, "launcher_sha256": sha(Path(__file__)),
                    "session_deadline_utc": deadline.isoformat(), "cuda_preflight_sha256": preflight_sha,
                    "command": command, "environment": env_record, "started_utc": spawn_time.isoformat()}
        try:
            adjudicate_pod.continuity(first, proposed)
        except ValueError as error:
            raise SystemExit(f"attempt 2 refused: {error}")
    record = {"attempt": attempt, "output": str(output), "commit": current_commit, "sources_sha256": current_sources,
              "launcher_sha256": sha(Path(__file__)), "command": command, "timeout_seconds": timeout,
              "session_deadline_utc": deadline.isoformat(), "environment": env_record,
              "cuda_preflight_sha256": preflight_sha, "remaining_seconds_at_spawn": remaining,
              "started_utc": spawn_time.isoformat()}
    started = time.monotonic()
    with log_path(output).open("xb") as console:
        child = subprocess.Popen(command, stdout=console, stderr=subprocess.STDOUT, cwd=root, env=env,
                                 start_new_session=True)
        record["pid"] = child.pid
        try:
            code, timed_out = child.wait(timeout=timeout), False
        except subprocess.TimeoutExpired:
            if hasattr(os, "killpg"):
                os.killpg(child.pid, signal.SIGKILL)
            else:
                child.kill()
            code, timed_out = child.wait(), True
    text = log_path(output).read_text(encoding="utf-8", errors="replace")
    found = MANIFEST_LINE.findall(text)
    stops = {name: json.loads((output / name).read_text(encoding="utf-8"))
             for name in ("resource-stop.json", "guard-fault.json") if (output / name).exists()}
    record.update({"ended_utc": clock().isoformat(), "elapsed_seconds": round(time.monotonic() - started, 3),
                   "exit_code": code, "timed_out": timed_out, "child_reaped": child.returncode is not None,
                   "console_sha256": sha(log_path(output)),
                   "captured_manifest_sha256": found[-1] if found and code == 0 and not timed_out else None,
                   "manifest_sha256_at_exit": sha(output / "manifest.json") if (output / "manifest.json").exists() else None,
                   "output_inventory": inventory(output), "stop_records": stops})
    assert set(record) == RECORD_KEYS
    with exit_path(output).open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=1)
    print(json.dumps({k: record[k] for k in ("attempt", "exit_code", "timed_out", "elapsed_seconds",
                                              "captured_manifest_sha256")}, indent=1), flush=True)
    return record


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: launch_graded.py <fixed attempt output> <model-dir> <pod fuse time, ISO 8601 UTC>")
    launch(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])


if __name__ == "__main__":
    main()
