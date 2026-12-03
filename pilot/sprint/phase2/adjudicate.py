"""Adjudication of a Phase 2 session (docs/sprint-phase2-v1.md, revision 2). Two parts:

1. Execution audit (is this the frozen experiment, completely run?): SHA256SUMS present and verified (off-pod); the
   material at the session's recorded commit (git show) has the recorded digest and equals the material given; the
   session's model revision and every verified file digest equal olmo_profile.SPEC_32B; the tree was clean; the
   phase2 step exited 0 and the session recorded its end and disposition; every ledger row is bound to the frozen
   material (family digest, prefix text, chosen variant, neutral sentence); every expected row is present exactly
   once (screen: every family and variant; exploration: every eligible exploration family x configuration x arm;
   validation: every validation family x the selected configuration x arm), with no duplicates and no extra rows; the
   exploration and validation ledgers exist exactly when the decisions say those steps run.
2. Decisions: the eligibility decision, selection, verdict and disposition recomputed from the ledgers with rules.py,
   compared with the session's own files (exact JSON equality after a round trip).
A failed audit makes the session invalid (disposition "invalid"), which is distinct from a scientific failure.
Writes <out>/<name> (default adjudication-offpod.json) and exits 1 on any failure.
Usage: python -B pilot/sprint/phase2/adjudicate.py <session dir> <material json> [--onpod] [--name NAME]
  --onpod: run before SHA256SUMS exists (the pod's own check); the off-pod run is authoritative.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent), str(ROOT / "pilot/screen_olmo")]
from harness import digest  # noqa: E402
from explore_histories import NEUTRAL  # noqa: E402
import rules  # noqa: E402
from phase2 import families_for  # noqa: E402

MATERIAL_PATH = "pilot/sprint/phase2/phase2-material-v1.json"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def ledger(path):
    p = Path(path)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else None


def roundtrip(value):
    return json.loads(json.dumps(value))


def sums_ok(out):
    sums = out / "SHA256SUMS"
    if not sums.exists():
        return None
    listed = set()
    for line in sums.read_text(encoding="utf-8").splitlines():
        want, name = line.split(maxsplit=1)
        name = name.lstrip("*").removeprefix("./")
        listed.add(name)
        if not (out / name).exists() or hashlib.sha256((out / name).read_bytes()).hexdigest() != want:
            return False
    present = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    unlisted = present - listed - {"SHA256SUMS"} - {p for p in present if p.startswith("adjudication-offpod")}
    return not unlisted


def history_audit(rows, families, configs, n_layers, problems, label):
    """Every (word, configuration, arm) exactly once, rows bound to the family as run, nothing else."""
    if rows is None:
        problems.append(f"{label}: ledger missing")
        return
    expected = {(f["word"], rules.config_key(c), a) for f in families for c in configs for a in rules.ARMS}
    by_word = {f["word"]: f for f in families}
    seen = set()
    for r in rows:
        if r["kind"] == "session":
            continue
        if r["kind"] != "history_arm":
            problems.append(f"{label}: unexpected row kind {r['kind']}")
            continue
        c = r["config"]
        key = (c["word"], rules.config_key(c), c["arm"])
        if key in seen:
            problems.append(f"{label}: duplicate {key}")
        seen.add(key)
        if key not in expected:
            problems.append(f"{label}: unexpected {key}")
            continue
        if c.get("family_sha256") != digest(by_word[c["word"]]):
            problems.append(f"{label}: family digest differs for {key}")
        if c.get("bridge") != NEUTRAL:
            problems.append(f"{label}: neutral sentence differs for {key}")
        if not set(rules.selection_layers(n_layers)) <= set(c.get("probe_layers", [])):
            problems.append(f"{label}: probe layers missing for {key}")
    missing = expected - seen
    if missing:
        problems.append(f"{label}: {len(missing)} expected rows missing")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("material", type=Path)
    parser.add_argument("--onpod", action="store_true")
    parser.add_argument("--name", default=None)
    args = parser.parse_args()
    out = args.out
    name = args.name or ("adjudication-onpod.json" if args.onpod else "adjudication-offpod.json")
    material = load(args.material)
    session = load(out / "session.json")
    problems = []

    sums = sums_ok(out)
    if sums is False or (sums is None and not args.onpod):
        problems.append(f"SHA256SUMS {'missing' if sums is None else 'failed'}")
    try:
        at_commit = json.loads(subprocess.check_output(["git", "show", f"{session['commit']}:{MATERIAL_PATH}"],
                                                       cwd=ROOT, text=True, encoding="utf-8"))
        if digest(at_commit) != session["material_sha256"] or digest(material) != session["material_sha256"]:
            problems.append("material digest differs from the session's commit")
    except subprocess.CalledProcessError:
        problems.append("material not found at the session's commit")
    from olmo_profile import SPEC_32B
    model = session.get("model", {})
    if model.get("revision") != SPEC_32B["revision"] or model.get("files_sha256") != SPEC_32B["files"]:
        problems.append("model revision or file digests differ from SPEC_32B")
    if not session.get("tree_clean"):
        problems.append("tree not clean at session start")
    if "ended_utc" not in session or "disposition" not in session:
        problems.append("session did not record its end")
    steps = out / "steps.tsv"
    if not steps.exists() or not any(l.split("\t")[:2] == ["phase2", "0"] for l in steps.read_text(encoding="utf-8").splitlines()):
        problems.append("phase2 step did not exit 0")

    n_layers = session.get("n_layers", 64)
    screen_rows = ledger(out / "screen.jsonl") or []
    want_fam = {(g, f["word"]): f for g in ("exploration", "validation_pool") for f in material[g]}
    seen_fam, seen_pre = set(), set()
    for r in screen_rows:
        if r["kind"] == "session":
            continue
        c = r["config"]
        if r["kind"] == "screen_family":
            key = (c["group"], c["word"])
            if key in seen_fam or key not in want_fam or c.get("family_sha256") != digest(want_fam[key]):
                problems.append(f"screen: bad or duplicate family row {key}")
            seen_fam.add(key)
        elif r["kind"] == "screen_prefix":
            key = (c["group"], c["word"], c["variant"])
            fam = want_fam.get(key[:2])
            if key in seen_pre or fam is None or c.get("prefix") != fam["prefixes"].get(key[2]) or c.get("neutral") != NEUTRAL:
                problems.append(f"screen: bad or duplicate prefix row {key}")
            seen_pre.add(key)
        else:
            problems.append(f"screen: unexpected row kind {r['kind']}")
    if seen_fam != set(want_fam) or seen_pre != {(g, w, v) for g, w in want_fam for v in rules.VARIANTS}:
        problems.append("screen: coverage incomplete")

    checks = {}
    screen = rules.eligibility(screen_rows, material["validation_order"], n_layers)
    checks["screen_decision"] = roundtrip(screen) == load(out / "screen-decision.json")
    explore, validate = ledger(out / "explore.jsonl"), ledger(out / "validate.jsonl")
    selected = judged = None
    if screen["enough_exploration"]:
        history_audit(explore, families_for(material, "exploration", screen["exploration"]),
                      rules.configurations(n_layers), n_layers, problems, "explore")
        if explore is not None:
            selected = rules.selection(explore, sorted(screen["exploration"]), n_layers, screen["calibration"])
            checks["selection"] = roundtrip(selected) == load(out / "selection.json")
    elif explore is not None:
        problems.append("explore: ledger present although the screen stops the session")
    runs_validation = selected is not None and selected["gate_passed"] and screen["enough_validation"]
    if runs_validation:
        history_audit(validate, families_for(material, "validation_pool", screen["validation"]),
                      [selected["selected"]["config"]], n_layers, problems, "validate")
        if validate is not None:
            judged = rules.verdict(validate, list(screen["validation"]), selected["selected"], screen["calibration"])
            checks["verdict"] = roundtrip(judged) == load(out / "verdict.json")
    elif validate is not None:
        problems.append("validate: ledger present although the decisions do not run validation")
    recomputed = rules.disposition(screen, selected, judged)
    checks["disposition"] = recomputed == session.get("disposition")
    valid = not problems
    result = {"session_commit": session.get("commit"), "valid": valid, "audit_problems": problems,
              "decision_checks": checks, "decisions_agree": all(checks.values()),
              "disposition": rules.disposition(screen, selected, judged, valid=valid)}
    result["passed"] = valid and result["decisions_agree"]
    (out / name).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=1))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
