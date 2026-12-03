"""Off-pod adjudication of a Phase 2 session (docs/sprint-phase2-v1.md): recompute the eligibility decision, the
selection and the verdict from the copied ledgers with rules.py, and compare them with the session's own JSON files.

Checks: SHA256SUMS verify; the material in the repository at the session's commit has the recorded digest; every
recomputed decision equals the one written on the pod (exact JSON equality after a round trip); the recomputed
disposition equals session.json's. Writes <name> (default adjudication-offpod.json; the pod writes
adjudication-onpod.json before SHA256SUMS) beside the session files and exits 1 on any mismatch.
Usage: python -B pilot/sprint/phase2/adjudicate.py <session dir> <material json> [<name>]
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from harness import digest  # noqa: E402
import rules  # noqa: E402


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def rows(path):
    p = Path(path)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else None


def roundtrip(value):
    return json.loads(json.dumps(value))


def main():
    out, material_path = Path(sys.argv[1]), Path(sys.argv[2])
    material = load(material_path)
    session = load(out / "session.json")
    checks = {}
    sums = out / "SHA256SUMS"
    if sums.exists():
        bad = []
        for line in sums.read_text(encoding="utf-8").splitlines():
            want, name = line.split(maxsplit=1)
            name = name.lstrip("*").removeprefix("./")
            if hashlib.sha256((out / name).read_bytes()).hexdigest() != want:
                bad.append(name)
        checks["sha256sums"] = not bad
    else:
        checks["sha256sums"] = None
    checks["material_digest"] = digest(material) == session["material_sha256"]
    n_layers = session["n_layers"]
    screen = rules.eligibility(rows(out / "screen.jsonl"), material["validation_order"], n_layers)
    checks["screen_decision"] = roundtrip(screen) == load(out / "screen-decision.json")
    selected = judged = None
    explore = rows(out / "explore.jsonl")
    if explore is not None:
        selected = rules.selection(explore, sorted(screen["exploration"]), n_layers)
        checks["selection"] = roundtrip(selected) == load(out / "selection.json")
    validate = rows(out / "validate.jsonl")
    if validate is not None:
        judged = rules.verdict(validate, list(screen["validation"]), selected["selected"])
        checks["verdict"] = roundtrip(judged) == load(out / "verdict.json")
    disposition = rules.disposition(screen, selected, judged)
    checks["disposition"] = disposition == session.get("disposition")
    result = {"session_commit": session["commit"], "disposition": disposition, "checks": checks,
              "passed": all(v is not False for v in checks.values())}
    name = sys.argv[3] if len(sys.argv) > 3 else "adjudication-offpod.json"
    (out / name).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=1))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
