"""Verify a completed P4 v2 run from saved scores without loading the model."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "redesign"))
from ledger import DATA, load_families, semantic_sense, summarize, validate_ledger
from qualify import replay_null


def check(actual, expected, field):
    if actual != expected:
        raise ValueError(f"Inconsistent {field}: expected {expected!r}, got {actual!r}")


def measure(row):
    """Rebuild gate inputs from token-level log probabilities and probe cosines."""
    natural = row["natural_tokens"]
    if not natural:
        raise ValueError("Empty natural input")
    check(row["probe_index"], len(natural) - 1, "probe position")
    questions = row["answers"]
    check(len(questions), 2, "question count")
    margins = []
    for question in questions:
        check(len(question["answers"]), 2, "candidate count")
        first, second = question["answers"]
        length = len(first["targets"])
        if not length or first["targets"] == second["targets"]:
            raise ValueError("Expected distinct, nonempty targets")
        check(len(second["targets"]), length, "candidate token length")
        prefix = first["tokens"][:-length]
        if len(prefix) <= len(natural) or prefix[:len(natural)] != natural:
            raise ValueError("Question changed natural input or lacked a question suffix")
        totals = []
        for candidate in (first, second):
            check(candidate["tokens"], prefix + candidate["targets"], "candidate tokens")
            check(candidate["positions"], list(range(len(prefix) - 1, len(prefix) + length - 1)),
                  "causal scoring positions")
            logs = candidate["token_log_probs_nats"]
            check(len(logs), length, "token score count")
            if any(not math.isfinite(value) or value > 0 for value in logs):
                raise ValueError("Invalid log probability")
            totals.append(sum(logs))
            check(candidate["answer_log_prob_nats"], totals[-1], "answer log probability")
        margins.append(totals[0] - totals[1])
        check(question["margin_nats"], margins[-1], "question margin")
    check(row["raw_margins_nats"], margins, "raw question margins")

    probe = row["probe"]
    first, second = probe["cosines"]
    similarity = probe["prototype_cosine"]
    if not all(math.isfinite(value) for value in (first, second, similarity)):
        raise ValueError("Nonfinite probe cosine")
    separation = 1.0 - similarity
    difference = first - second
    score = difference / (separation / 2.0) if separation >= 0.002 else None
    sense = None
    if score is not None and abs(score) > 0.15:
        sense = int(score < 0)
    check(probe["cosine_difference"], difference, "probe cosine difference")
    check(probe["score"], score, "probe score")
    check(probe["sense"], sense, "probe sense")
    return margins, sense


def audit_rows(rows, families):
    validate_ledger(rows, families)
    for row in rows:
        try:
            margins, probe_sense = measure(row)
            if row["kind"] == "null":
                repeat = row["replay"]["repeat"]
                measure(repeat)
                check(row["replay"], replay_null(row, repeat), "null replay")
                baseline = margins
            else:
                adjusted = [m - b for m, b in zip(margins, baseline, strict=True)]
                sense = semantic_sense(margins, adjusted)
                check(row["adjusted_margins_nats"], adjusted, "adjusted margins")
                check(row["behavior"], sense, "behavior sense")
                check(row["joint"], sense if sense == probe_sense else None, "joint sense")
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"{row['family']} {row['phase']} {row['kind']} {row['passage']!r}: {exc}") from exc
    return summarize(rows, families)


def check_source(path, digest):
    # Git checkouts on Windows may represent the same frozen file with CRLF.
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    if digest not in {hashlib.sha256(data).hexdigest() for data in (raw, lf, lf.replace(b"\n", b"\r\n"))}:
        raise ValueError(f"Manifest fingerprint differs from the frozen {path.name}")


def audit(folder):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    events = (folder / "events.jsonl").read_bytes()
    check(hashlib.sha256(events).hexdigest(), manifest["events_sha256"], "event digest")
    signature = manifest["signature"]
    check_source(DATA, signature["dataset_sha256"])
    check_source(DATA.parents[2] / "docs" / "p4-instrument-v2.md", signature["protocol_sha256"])
    summary = audit_rows([json.loads(line) for line in events.splitlines()], load_families())
    saved = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    check(saved, summary, "run summary")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.folder), indent=2))
    except (OSError, KeyError, ValueError, TypeError) as exc:
        sys.exit(f"Artifact verification failed: {exc}")
