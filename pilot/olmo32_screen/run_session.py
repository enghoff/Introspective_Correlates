"""The single entry point for one OLMo 3.1 32B screen session (docs/olmo32-screen-v1.md), run on the pod after setup_pod.sh.

Usage:
  session 1: python -B pilot/olmo32_screen/run_session.py <pod fuse, ISO 8601 with UTC offset> 1
  session 2: python -B pilot/olmo32_screen/run_session.py <fuse> 2 --prior <session-1 directory> --censuses graded,v1

Before any census, the runner checks that the repository is clean and records its commit; that the work directory holds
no output of an earlier session (the launchers' output names are fixed, so session 1's outputs, consoles and logs must
first be moved into their own directory); and, in session 2, that session 1's record names this same commit, that
session 1 is admissible on its off-pod adjudications (decide_olmo32.admission, which the investigator writes into session
1's directory as offpod-adjudication-<census>.json or .failed), and that those authenticated censuses permit the planned
censuses (decide_olmo32.session2_plan_errors): session 1's decision must be invalid or incomplete, and the plan may hold
only missing censuses and at most one repairable invalid census. The admission evidence goes into session.json. Any
breach stops with exit status 2 before any preflight or paid census.

For each census in the fixed order graded (primary), v1 (gate 1), redesign (secondary), restricted in session 2 to the
censuses named:
1. scheduling: the census starts only if the time left to the fuse is at least max(3,600 s, 1.5 x the longest census
   block measured so far in this session + the 900 s export reserve); otherwise skipped-<census>.json;
2. its CUDA preflight to its tagged record; a failed preflight gives skipped-<census>.json;
3. attempt 1 through its frozen launcher; no exit record means the launcher refused it: skipped-<census>.json;
4. attempt 2 only if attempt 1 ended as a resource-only stop (decide_olmo32.end_of), the census has not used its one
   retry in session 1, and the launcher admits it. A launcher refusal for time ("not started") is expected and leaves
   the resource stop; any other launch of attempt 2 that leaves no exit record fails the session;
5. the final attempt, classified by the adjudicators' resource-only rule (decide_olmo32.end_of): completed -> combined
   adjudication to adjudication-<census>.json, or adjudication-<census>.failed; a resource-only stop ->
   resource-<census>.json and no adjudication; any other end -> no adjudication (authentication classes it invalid).
session.json records the session, its commit, its censuses, each census's outcome, block seconds and attempts used, and
in session 2 the digest of session 1's record. In session 1, decide_olmo32.py then writes decision-onpod.json; a session-2
decision needs both sessions' records and is made off the pod.
Exit status: 2 for invalid arguments, a fuse without a UTC offset, a missing repository, interpreter or model, a dirty
tree, leftover session outputs or a session 2 that is not permitted, before any census; otherwise 0 only if every planned census ended adjudicated, as a scheduling skip or as a resource stop, and
the session-1 decision was written; else 1.
"""

from __future__ import annotations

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
sys.path[:0] = [str(HERE)]

import decide_olmo32 as d32  # noqa: E402

ORDER = d32.CENSUSES
PACKAGES = {"graded": "graded_contrast", "v1": "screen_olmo", "redesign": "report_redesign"}
START_MARGIN, EXPORT_RESERVE, GROWTH = 3600, 900, 1.5
CUBLAS = ":4096:8"
TIME_REFUSAL = "not started"
TAIL = 4000


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stop(message):
    print(message, file=sys.stderr)
    raise SystemExit(2)


def parse_fuse(text):
    try:
        fuse = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        stop(f"fuse {text!r} is not an ISO 8601 time")
    if fuse.tzinfo is None:
        stop("fuse must carry a UTC offset")
    return fuse


def required_seconds(blocks):
    """Seconds needed before a census may start: the fixed margin, or 1.5 x the longest measured block plus export."""
    return max(START_MARGIN, GROWTH * max(blocks, default=0.0) + EXPORT_RESERVE)


def exit_record(work, name):
    path = work / f"{name}-exit.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


class Session:
    def __init__(self, work, python, model, fuse, number, censuses, prior=None, *, commit, runner=subprocess.run,
                 clock=lambda: datetime.now(timezone.utc), names=None, end_of=d32.end_of):
        """prior: None in session 1; in session 2 {"sha256": digest of session 1's record, "attempts_used": {census: n},
        "admission": decide_olmo32.admission evidence}."""
        self.work, self.python, self.model, self.fuse = Path(work), str(python), Path(model), fuse
        self.number, self.censuses, self.prior, self.commit = number, list(censuses), prior, commit
        self.runner, self.clock, self.end_of = runner, clock, end_of
        self.names = names or (lambda census: d32.launcher_names(census))
        self.env = dict(os.environ, IC_OLMO_CHECKPOINT=d32.CHECKPOINT_32B, CUBLAS_WORKSPACE_CONFIG=CUBLAS)
        self.blocks, self.record, self.ok = [], {}, True

    def remaining(self):
        return (self.fuse - self.clock()).total_seconds()

    def call(self, command, log):
        """Run a command; its stdout and stderr go to the log. Returns the exit code, stdout and the log's tail."""
        done = self.runner(command, cwd=ROOT, env=self.env, capture_output=True, text=True)
        text = (done.stdout or "") + (done.stderr or "")
        (self.work / log).write_text(text, encoding="utf-8")
        return done.returncode, done.stdout or "", text[-TAIL:]

    def skip(self, census, reason, **detail):
        value = dict(census=census, reason=reason, utc=self.clock().isoformat(), **detail)
        (self.work / f"skipped-{census}.json").write_text(json.dumps(value, indent=1), encoding="utf-8")
        return {"outcome": "skipped", "reason": reason}

    def retry_used_before(self, census):
        return bool(self.prior and self.prior["attempts_used"].get(census, 0) >= 2)

    def census(self, census):
        attempts, preflight = self.names(census)
        a1, a2 = (str(self.work / a) for a in attempts)
        package = PACKAGES[census]
        launcher, adjudicator = d32.LAUNCHERS[census], d32.ADJUDICATORS[census]
        need, left = required_seconds(self.blocks), self.remaining()
        if left < need:
            return self.skip(census, "scheduling", remaining_seconds=round(left), required_seconds=round(need))
        start = time.monotonic()
        try:
            rc, _, tail = self.call([self.python, "-B", "pilot/screen_olmo/cuda_preflight.py", str(self.model),
                                  str(self.work / preflight)], f"preflight-{census}.log")
            if rc != 0:
                self.ok = False
                return self.skip(census, "cuda_preflight_failed", exit_code=rc, output_tail=tail)
            launch = [self.python, "-B", f"pilot/{package}/{launcher}.py"]
            rc, _, tail = self.call(launch + [a1, str(self.model), self.fuse.isoformat()], f"launch-{census}-1.log")
            first = exit_record(self.work, attempts[0])
            if first is None:
                self.ok = False
                return self.skip(census, "launcher_refused_attempt_1", exit_code=rc, output_tail=tail)
            used, final, retry = 1, first, None
            if self.end_of(first, census) == "resource_only" and not self.retry_used_before(census):
                rc, _, tail = self.call(launch + [a2, str(self.model), self.fuse.isoformat()], f"launch-{census}-2.log")
                second = exit_record(self.work, attempts[1])
                if second is not None:
                    used, final = 2, second
                elif rc != 0 and TIME_REFUSAL in tail:
                    retry = {"attempt_2": "refused_for_time", "exit_code": rc}
                else:
                    self.ok = False
                    retry = {"attempt_2": "launch_failed", "exit_code": rc, "output_tail": tail}
            end = self.end_of(final, census)
            result = {"attempts_used": used, "final_attempt_end": end}
            if retry is not None:
                result["retry"] = retry
            if end == "completed":
                rc, out, tail = self.call([self.python, "-B", f"pilot/{package}/{adjudicator}.py", a1, str(self.model)],
                                          f"adjudication-{census}.log")
                if rc == 0:
                    (self.work / f"adjudication-{census}.json").write_text(out, encoding="utf-8")
                    result["outcome"] = "adjudicated"
                else:
                    self.ok = False
                    (self.work / f"adjudication-{census}.failed").write_text(tail, encoding="utf-8")
                    result["outcome"] = "adjudication_failed"
            elif end == "resource_only":
                (self.work / f"resource-{census}.json").write_text(json.dumps(
                    {"census": census, "attempts_used": used, "utc": self.clock().isoformat()}, indent=1), encoding="utf-8")
                result["outcome"] = "resource_stop"
            else:
                self.ok = False
                result["outcome"] = "failed_unadjudicated"
            return result
        finally:
            self.blocks.append(time.monotonic() - start)

    def run(self):
        record = {"session": self.number, "commit": self.commit, "censuses_planned": self.censuses,
                  "fuse_utc": self.fuse.isoformat(), "started_utc": self.clock().isoformat(), "prior_session_sha256": None,
                  "censuses": {}}
        if self.prior is not None:
            record["prior_session_sha256"] = self.prior["sha256"]
            record["admission"] = self.prior["admission"]
        for census in ORDER:
            if census in self.censuses:
                record["censuses"][census] = self.census(census)
                print(f"{census}: {record['censuses'][census]['outcome']}", flush=True)
        record["block_seconds"] = [round(b, 1) for b in self.blocks]
        record["ended_utc"] = self.clock().isoformat()
        (self.work / "session.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
        if self.number == 1:
            rc, out, tail = self.call([self.python, "-B", "pilot/olmo32_screen/decide_olmo32.py", str(self.work)],
                                      "decision-onpod.log")
            if rc == 0:
                (self.work / "decision-onpod.json").write_text(out, encoding="utf-8")
            else:
                self.ok = False
                print("decision failed:\n" + tail, file=sys.stderr)
        return 0 if self.ok else 1


def parse(argv):
    """(fuse, session number, censuses, options); in session 2 options hold --prior."""
    if len(argv) < 2 or argv[1] not in ("1", "2"):
        stop("usage: run_session.py <fuse> 1 | <fuse> 2 --prior <session-1 directory> --censuses a,b")
    fuse, number = parse_fuse(argv[0]), int(argv[1])
    options = dict(zip(argv[2::2], argv[3::2]))
    if len(argv[2:]) % 2 or set(options) - {"--prior", "--censuses"}:
        stop("unknown or incomplete options")
    if number == 1:
        if options:
            stop("session 1 takes no options")
        return fuse, number, list(ORDER), {}
    if "--prior" not in options or "--censuses" not in options:
        stop("session 2 needs --prior and --censuses")
    censuses = options["--censuses"].split(",")
    if not censuses or set(censuses) - set(ORDER) or len(set(censuses)) != len(censuses):
        stop("censuses must be distinct names from graded, v1, redesign")
    return fuse, number, [c for c in ORDER if c in censuses], options


def git_commit(root=ROOT, runner=subprocess.run):
    """The clean repository's full commit; stops if the tree is dirty."""
    head = runner(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True)
    status = runner(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True)
    commit = (head.stdout or "").strip()
    if head.returncode != 0 or status.returncode != 0 or not d32.is_commit(commit):
        stop("cannot read the repository's commit")
    if (status.stdout or "").strip():
        stop("the repository tree is dirty")
    return commit


def leftovers(work, names=None):
    """Files or directories in the work directory that an earlier session left under this session's fixed names."""
    names = names or d32.launcher_names
    found = [p for p in ("session.json", "decision-onpod.json", "decision-onpod.log") if (Path(work) / p).exists()]
    for census in ORDER:
        attempts, preflight = names(census)
        fixed = [*attempts, *(f"{a}-exit.json" for a in attempts), *(f"{a}.log" for a in attempts), preflight,
                 f"skipped-{census}.json", f"resource-{census}.json", f"adjudication-{census}.json",
                 f"adjudication-{census}.failed", f"preflight-{census}.log", f"launch-{census}-1.log",
                 f"launch-{census}-2.log", f"adjudication-{census}.log"]
        found += [f for f in fixed if (Path(work) / f).exists()]
    return found


def prior_state(prior_dir, commit, censuses, work, names=None, spec=None):
    """Admit session 2 on session 1's off-pod adjudications and check the plan; returns the Session prior, or stops."""
    prior_dir = Path(prior_dir)
    if prior_dir.resolve() == Path(work).resolve():
        stop("session 1's outputs must be moved out of the work directory first")
    if not (prior_dir / "session.json").exists():
        stop(f"{prior_dir} holds no session.json")
    record, digest = d32.read_session(prior_dir)
    if record.get("session") != 1:
        stop("the prior record must be session 1's")
    if record.get("commit") != commit:
        stop(f"session 1 ran at {record.get('commit')}; session 2 must run at the same commit, not {commit}")
    try:
        entries, evidence = d32.admission(prior_dir, names or d32.launcher_names, spec or d32.spec_32b())
    except (ValueError, KeyError, OSError) as error:
        stop(f"session 1 does not admit a session 2: {error}")
    errors = d32.session2_plan_errors(entries, censuses)
    if errors:
        stop("session 2 is not permitted: " + "; ".join(errors))
    return {"sha256": digest, "attempts_used": {n: e["attempts_used"] for n, e in entries.items()}, "admission": evidence}


def main(argv=None, work=Path("/workspace")):
    argv = sys.argv[1:] if argv is None else argv
    if os.environ.get("IC_OLMO_CHECKPOINT", d32.CHECKPOINT_32B) != d32.CHECKPOINT_32B:
        stop("IC_OLMO_CHECKPOINT selects another checkpoint")
    os.environ["IC_OLMO_CHECKPOINT"] = d32.CHECKPOINT_32B
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = CUBLAS
    fuse, number, censuses, options = parse(argv)
    python, model = work / "venv/bin/python", work / "olmo-3.1-32b-instruct"
    for path in (work, python, model, ROOT / ".git"):
        if not path.exists():
            stop(f"{path} is missing")
    if Path.cwd().resolve() != ROOT:
        stop(f"run from the repository root {ROOT}")
    commit = git_commit()
    found = leftovers(work)
    if found:
        stop(f"the work directory holds earlier session outputs: {found}")
    prior = None
    if number == 2:
        prior = prior_state(options["--prior"], commit, censuses, work)
    session = Session(work, python, model, fuse, number, censuses, prior, commit=commit)
    print(f"session {number} at {commit} start {session.clock().isoformat()}, {session.remaining():.0f} s to the fuse",
          flush=True)
    raise SystemExit(session.run())


if __name__ == "__main__":
    main()
