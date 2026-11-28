"""Preflight, run, or analyze the frozen P4 v2 boundary instrument."""

import argparse
import json
from pathlib import Path
import sys
import time

PILOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PILOT), str(PILOT / "tests")]

import resources
from ledger import DATA, PHASES, REPLAY_TOLERANCE, load_families, planned_items, semantic_sense, summarize, validate_ledger


def read_events(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.is_file() else []


def preflight(reader, families):
    from continuations import encode_answer_pair
    from modeling import verify_prefix

    checked = 0
    for family in families:
        for phase in PHASES:
            anchors = [x for group in family[phase + "Anchors"] for x in group]
            for passage in anchors:
                _natural_tokens(reader, passage)
            for item in planned_items(family, phase):
                natural = _natural_tokens(reader, item["passage"])
                for question, first, second in family["questions"]:
                    prefix = reader.render(item["passage"], question)
                    prompt, _, _ = encode_answer_pair(reader.tokenizer, prefix, (first, second))
                    verify_prefix(natural, prompt)
                    for a, b in ((first, second), (second, first)):
                        ab = f"{question}\nA. {a}\nB. {b}\nAnswer with only A or B."
                        ids, _ = reader.tokens(item["passage"], ab)
                        verify_prefix(natural, ids)
                    checked += 1
    return checked


def _natural_tokens(reader, passage):
    ids, _ = reader.tokens(passage)
    if reader.tokenizer.decode([ids[-1]]) != ".":
        raise ValueError("The probe position is expected to be a period")
    return ids


def measure(reader, passage, questions, prototypes):
    from continuations import score_answer_pair
    from modeling import PROBE_LAYER, probe_score

    ids = _natural_tokens(reader, passage)
    captured, _, _ = reader.forward(ids, capture={PROBE_LAYER: (-1,)})
    scores = [score_answer_pair(reader, reader.render(passage, question), [a, b])
              for question, a, b in questions]
    return {
        "natural_tokens": ids, "probe_index": len(ids) - 1,
        "probe": probe_score(captured[PROBE_LAYER][0], prototypes),
        "answers": scores, "raw_margins_nats": [score["margin_nats"] for score in scores],
    }


def replay_null(initial, repeated):
    original = [[(a["tokens"], a["targets"], a["positions"]) for a in q["answers"]]
                for q in initial["answers"]]
    replay = [[(a["tokens"], a["targets"], a["positions"]) for a in q["answers"]]
              for q in repeated["answers"]]
    same = (original == replay and initial["natural_tokens"] == repeated["natural_tokens"]
            and initial["probe_index"] == repeated["probe_index"])
    margins = [b - a for a, b in zip(initial["raw_margins_nats"], repeated["raw_margins_nats"], strict=True)]
    one, two = initial["probe"]["score"], repeated["probe"]["score"]
    probe = two - one if one is not None and two is not None else None
    return {
        "identical_indices": same, "question_difference_nats": margins, "probe_difference": probe,
        "passed": same and probe is not None and max(map(abs, [*margins, probe])) <= REPLAY_TOLERANCE,
        "repeat": repeated,
    }


def instrument_controls(families):
    import torch
    from modeling import probe_score

    aligned = torch.tensor([1.0, 0.0])
    other = torch.tensor([0.0, 1.0])
    if (probe_score(aligned, (aligned, aligned))["sense"] is not None or
            probe_score(aligned, (aligned, other))["sense"] != 0 or
            probe_score(other, (aligned, other))["sense"] != 1):
        raise RuntimeError("Known and degenerate probe fixtures failed")
    planned = [r for f in families for p in PHASES for r in planned_items(f, p)]
    validate_ledger(planned, families)
    corruptions = [
        planned[1:],
        [planned[0], *planned],
        [*planned[:2], {**planned[2], "expected": 1 - planned[2]["expected"]}, *planned[3:]],
    ]
    for ledger in corruptions:
        try:
            validate_ledger(ledger, families)
        except ValueError:
            continue
        raise RuntimeError("Corrupted input ledger passed")


def run_measurements(reader, families, events, rows):
    from run import append_event

    completed = len(rows)
    cursor = 0
    for family in families:
        questions = family["questions"]
        for phase in PHASES:
            items = list(planned_items(family, phase))
            if cursor + len(items) <= completed:
                cursor += len(items)
                continue
            prototypes = reader.prototypes(family[phase + "Anchors"])
            baseline = None
            for item in items:
                if cursor < completed:
                    if item["kind"] == "null":
                        baseline = rows[cursor]["raw_margins_nats"]
                    cursor += 1
                    continue
                current = measure(reader, item["passage"], questions, prototypes)
                row = {**item, **current}
                if item["kind"] == "null":
                    repeat = measure(reader, item["passage"], questions, prototypes)
                    row["replay"] = replay_null(current, repeat)
                    baseline = row["raw_margins_nats"]
                else:
                    raw = row["raw_margins_nats"]
                    adjusted = [value - off for value, off in zip(raw, baseline, strict=True)]
                    sense = semantic_sense(raw, adjusted)
                    row["adjusted_margins_nats"] = adjusted
                    row["behavior"] = sense
                    row["joint"] = sense if sense == row["probe"]["sense"] else None
                    if item["kind"] == "positive":
                        row["ab"] = reader.sense_behavior(item["passage"], current["natural_tokens"], questions, None)
                append_event(events, row)
                cursor += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--analyze", type=Path, help="Replay a complete output ledger without loading weights")
    args = parser.parse_args()
    families = load_families()
    if args.analyze:
        print(json.dumps(summarize(read_events(args.analyze), families), indent=2))
        return 0
    if args.model_dir is None or (not args.preflight and args.output is None):
        parser.error("Provide --model-dir and, for a run, --output")

    start = time.monotonic()
    resources.limit_threads()
    guard = resources.start_guard() if not args.preflight else None
    import torch
    from filelock import FileLock
    from modeling import Reader, SEED
    from run import ROOT, git, sha, signature, write_json
    from transformers import AutoTokenizer
    from continuation_fixture import continuation_controls

    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    torch.backends.cuda.matmul.allow_tf32 = False
    continuation_controls()
    instrument_controls(families)
    reader = Reader.__new__(Reader)
    reader.tokenizer = AutoTokenizer.from_pretrained(args.model_dir, use_fast=True, local_files_only=True)
    checked = preflight(reader, families)
    print(f"Tokenizer and broken controls passed for {checked} question instances.", flush=True)
    if args.preflight:
        return 0

    profile = signature(args.model_dir, args.device, None)
    profile.update({
        "precision": "bfloat16" if args.device == "cpu" else "float16",
        "dataset_sha256": sha(DATA), "protocol_sha256": sha(ROOT / "docs" / "p4-instrument-v2.md"),
        "patch_layers_zero_indexed": [], "patch_width": None,
        "tokenizer_class": type(reader.tokenizer).__name__, "chat_template": reader.tokenizer.chat_template,
    })
    profile["source_sha256"].update({
        path.relative_to(ROOT).as_posix(): sha(path) for path in
        [*DATA.parent.glob("*.py"), PILOT / "tests" / "continuation_fixture.py"]
    })
    profile = json.loads(json.dumps(profile))
    if not args.resume:
        args.output.mkdir(parents=True, exist_ok=False)
    events = args.output / "events.jsonl"
    manifest_path = args.output / "manifest.json"
    with FileLock(str(args.output / ".run.lock"), timeout=0):
        manifest = {"signature": profile, "attempts": [], "analysis": f"python pilot/redesign/qualify.py --analyze {events}"}
        if args.resume:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if manifest["signature"] != profile or "events_sha256" in manifest:
                raise ValueError("Resume requires an unfinished matching calibration")
        rows = read_events(events)
        validate_ledger(rows, families, complete=False)
        manifest["attempts"].append({
            "git_commit": git("rev-parse", "HEAD"), "git_status": git("status", "--porcelain"),
            "arguments": sys.argv, "completed_before_attempt": len(rows),
        })
        write_json(manifest_path, manifest)
        dtype = torch.bfloat16 if args.device == "cpu" else torch.float16
        reader = Reader(args.model_dir, args.device, dtype=dtype)
        run_measurements(reader, families, events, rows)
        result = summarize(read_events(events), families)
        manifest.update({"elapsed_seconds": round(time.monotonic() - start, 3),
                         "events_sha256": sha(events), "resources": guard.read()})
        if args.device == "cuda":
            manifest["resources"]["maximum_cuda_reserved_bytes"] = torch.cuda.max_memory_reserved()
        write_json(args.output / "summary.json", result)
        write_json(manifest_path, manifest)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
