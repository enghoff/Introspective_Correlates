"""Run the frozen two-history development pilot, on Windows."""

import argparse
from dataclasses import replace
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

import resources

resources.limit_threads()

import torch
from filelock import FileLock

from analyze import analyze, calibration_gate
from modeling import (
    EPSILON, MODEL, PATCH_LAYERS, PROBE_LAYER, REVISION, SEED, SYSTEM, TARGET_WIDTH,
    WEIGHTS_SHA256, Reader, oriented_margin, probe_score, treatments, verify_prefix,
)


PILOT = Path(__file__).resolve().parent
ROOT = PILOT.parent
DATA = PILOT / "stimuli-v1.json"
PROTOCOL = ROOT / "docs" / "pilot-protocol-v1.md"
MODEL_FILES = ("config.json", "tokenizer.json", "tokenizer_config.json", "model.safetensors", "LICENSE")


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def signature(model_dir, device, causal_tolerance):
    weights = {name: sha(model_dir / name) for name in MODEL_FILES}
    if weights["model.safetensors"] != WEIGHTS_SHA256:
        raise ValueError("Checkpoint weights failed the pinned digest")
    return {
        "model": MODEL, "revision": REVISION, "model_files_sha256": weights,
        "source_sha256": {str(path.relative_to(ROOT)).replace("\\", "/"): sha(path)
                          for path in sorted(PILOT.glob("*.py"))},
        "dataset_sha256": sha(DATA), "protocol_sha256": sha(PROTOCOL),
        "device": device, "precision": "float16" if device == "cuda" else "float32",
        "device_name": torch.cuda.get_device_name() if device == "cuda" else platform.processor(),
        "torch_cuda": torch.version.cuda, "causal_tolerance_nats": causal_tolerance, "seed": SEED,
        "threads": torch.get_num_threads(), "attention": "eager", "batch_size": 1,
        "use_cache": False, "generation": None, "patch_layers_zero_indexed": PATCH_LAYERS,
        "patch_width": TARGET_WIDTH, "probe_layer_zero_indexed": PROBE_LAYER,
        "system": SYSTEM, "platform": platform.platform(),
        "python": sys.version, "packages": {d.metadata["Name"]: d.version for d in metadata.distributions()},
    }


def write_json(path, value):
    pending = path.with_suffix(".pending")
    pending.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    pending.replace(path)


def append_event(path, event):
    # A memory-limit stop leaves either the previous ledger or the full new row.
    old = path.read_bytes() if path.is_file() else b""
    record = (json.dumps(event, allow_nan=False) + "\n").encode("utf-8")
    next_path = path.with_suffix(".pending")
    next_path.write_bytes(old + record)
    next_path.replace(path)


def completed_pairs(events, development):
    if not events.is_file():
        return set()
    rows = [json.loads(line) for line in events.read_text(encoding="utf-8").splitlines()]
    keys = [(row["family"], row["correct"]) for row in rows if row["type"] == "history"]
    ordered = [(family["word"], correct) for family in development for correct in (0, 1)]
    if len(keys) != len(rows) or keys != ordered[:len(keys)]:
        raise ValueError("Partial ledger does not match the planned order")
    return set(keys)


def preflight(data):
    cal, dev = data["calibration"], data["development"]
    if len(cal) != 3 or len(dev) != 4 or len({f["word"] for f in cal + dev}) != 7:
        raise ValueError("Unexpected families or overlap between splits")
    for family in cal + dev:
        if len(family["questions"]) != 2 or len(family["clues"]) != 2:
            raise ValueError("A family needs two questions and two resolving clues")
        for key in ("anchors", "donors", "clear") if family in cal else ("anchors", "donors"):
            if len(family[key]) != 2 or any(len(pole) != 2 for pole in family[key]):
                raise ValueError(f"Expected two examples for each sense in {key}")


def rejected(call):
    try:
        call()
    except ValueError:
        return True
    return False


def flip(index):
    return None if index is None else 1 - index


def controls(reader, calibration, events, causal_tolerance):
    rows = []
    for family in calibration:
        prototypes = reader.prototypes(family["anchors"])
        for expected, texts in enumerate(family["clear"]):
            for passage in texts:
                measured, _ = reader.boundary(passage, family["questions"], prototypes)
                event = {"type": "known_sense", "family": family["word"], "passage": passage,
                         "expected": expected, "measured": measured}
                rows.append(event)
                append_event(events, event)

    family = calibration[0]
    prefix = family["clear"][0][0]
    fixture = {**family, "prefix": prefix}
    completed = prefix + " " + family["clues"][0]
    pref_ids, _ = reader.tokens(prefix)
    completed_ids, _ = reader.tokens(completed)
    verify_prefix(pref_ids, completed_ids)
    clue_id = completed_ids[len(pref_ids)]
    prototypes = reader.prototypes(family["anchors"])
    arms = treatments(reader, fixture, pref_ids)
    results = {}
    vectors = {}
    causal_error = {}
    for arm in ("clean", "sham", "donor_1"):
        patch = arms[arm]
        results[arm], vectors[arm] = reader.boundary(
            prefix, family["questions"], prototypes, patch, clue_id
        )
        _, full_logits, _ = reader.forward(completed_ids, intervention=patch, score_at=len(pref_ids) - 1)
        causal_error[arm] = abs(results[arm]["first_clue_surprisal_nats"] + float(full_logits[clue_id]))

    delta = float((vectors["clean"] - vectors["sham"]).abs().max())
    label_delta = max(abs(before[key] - after[key])
                      for before, after in zip(results["clean"]["behavior"]["raw"],
                                               results["sham"]["behavior"]["raw"], strict=True)
                      for key in ("log_a", "log_b"))
    equal = probe_score(vectors["clean"], (prototypes[0], prototypes[0]))
    edit = arms["donor_1"]
    malformed = {
        "shift_past_boundary": replace(edit, positions=tuple(pos + 1 for pos in edit.positions)),
        "shift_inside_prefix": replace(edit, positions=tuple(pos - 1 for pos in edit.positions)),
        "mismatched_donor": replace(edit, token_ids=(edit.token_ids[0], -1)),
    }
    inverted = [{**row, "measured": {**row["measured"], "sense": flip(row["measured"]["sense"])}}
                for row in rows]
    shifts = results["donor_1"]["edit_norms"]
    probe_delta = float((vectors["clean"] - vectors["donor_1"]).abs().max())
    checks = {
        "real_hook_changes_sites_and_readout": set(shifts) == set(PATCH_LAYERS) and
            all(min(norms) > EPSILON for norms in shifts.values()) and probe_delta > EPSILON,
        "causal_prefix_scores_agree": max(causal_error.values()) <= causal_tolerance,
        "sham_is_neutral": max(delta, label_delta) <= EPSILON and
            all(max(norms) == 0 for norms in results["sham"]["edit_norms"].values()),
        "equal_prototype_is_unresolved": equal["sense"] is None and equal["cosine_difference"] == 0,
        "inverted_calibration_fails": not calibration_gate(inverted)["passed"],
        "sense_orientation": oriented_margin(-2, -4, False) == 2 and
            oriented_margin(-4, -2, True) == 2 and oriented_margin(-2, -4, True) == -2,
        **{name: rejected(lambda: reader.forward(completed_ids, intervention=bad))
           for name, bad in malformed.items()},
    }
    append_event(events, {
        "type": "control_checks", "checks": checks, "fixture": prefix, "completed_tokens": completed_ids,
        "clue_id": clue_id, "score_index": len(pref_ids) - 1, "edit_positions": edit.positions,
        "causal_error_nats": causal_error, "sham_probe_delta": delta, "sham_label_delta_nats": label_delta,
        "patched_probe_delta": probe_delta, "branches": results,
    })


def histories(reader, development, events, completed):
    for family in development:
        if all((family["word"], sense) in completed for sense in (0, 1)):
            continue
        prefix = family["prefix"]
        pref_ids, _ = reader.tokens(prefix)
        prototypes = reader.prototypes(family["anchors"])
        arms = treatments(reader, family, pref_ids)
        for correct, clue in enumerate(family["clues"]):
            if (family["word"], correct) in completed:
                continue
            passage = prefix + " " + clue
            full_ids, _ = reader.tokens(passage)
            verify_prefix(pref_ids, full_ids)
            clue_id = full_ids[len(pref_ids)]
            raw = {}
            for arm, patch in arms.items():
                early, _ = reader.boundary(prefix, family["questions"], prototypes, patch, clue_id)
                late, _ = reader.boundary(passage, family["questions"], prototypes, patch)
                raw[arm] = {"early": early, "late": late}
            append_event(events, {
                "type": "history", "family": family["word"], "correct": correct,
                "edit_positions": arms["sham"].positions, "passage": passage, "arms": raw,
            })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "histories"))
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New output directory")
    parser.add_argument("--calibration", type=Path, help="Passing calibration run directory")
    parser.add_argument("--resume", action="store_true", help="Continue an interrupted history ledger")
    args = parser.parse_args()
    if args.resume and args.phase != "histories":
        parser.error("--resume applies only to histories")
    guard = resources.start_guard()
    start = time.monotonic()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.manual_seed(SEED)
    torch.use_deterministic_algorithms(True)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    preflight(data)
    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA is unavailable in this environment")
    torch.backends.cuda.matmul.allow_tf32 = False
    causal_tolerance = 0.02 if args.device == "cuda" else EPSILON
    sig = json.loads(json.dumps(signature(args.model_dir, args.device, causal_tolerance)))
    calibration_events_sha = None
    if args.phase == "histories":
        if args.calibration is None:
            parser.error("The history phase requires --calibration")
        calibration_manifest = json.loads((args.calibration / "manifest.json").read_text(encoding="utf-8"))
        calibration_events = args.calibration / "events.jsonl"
        calibration_events_sha = sha(calibration_events)
        calibration_summary = analyze(calibration_events)
        if (calibration_manifest["phase"] != "controls" or calibration_manifest["signature"] != sig or
                calibration_manifest.get("events_sha256") != calibration_events_sha or
                not calibration_summary["passed"]):
            raise ValueError("Calibration artifact is failed, incomplete or does not match this run")

    if args.resume and not args.output.is_dir():
        parser.error("Resume requires an existing output directory")
    if not args.resume:
        args.output.mkdir(parents=True, exist_ok=False)
    with FileLock(str(args.output / ".run.lock"), timeout=0):
        return execute(args, data, sig, calibration_events_sha, causal_tolerance, guard, start)


def execute(args, data, sig, calibration_events_sha, causal_tolerance, guard, start):
    events = args.output / "events.jsonl"
    manifest_path = args.output / "manifest.json"
    manifest = {
        "phase": args.phase,
        "analysis": f"python pilot/analyze.py {events}", "signature": sig,
        "input_calibration_sha256": calibration_events_sha, "attempts": [],
    }
    completed = set()
    if args.resume:
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if ("events_sha256" in existing or any(existing[key] != manifest[key] for key in (
            "phase", "signature", "input_calibration_sha256"
        ))):
            raise ValueError("Resume requires an unfinished matching run")
        completed = completed_pairs(events, data["development"])
        manifest = existing
    attempt = {
        "git_commit": git("rev-parse", "HEAD"), "git_status": git("status", "--porcelain"),
        "arguments": sys.argv, "completed_before_attempt": len(completed),
    }
    manifest["attempts"].append(attempt)
    write_json(manifest_path, manifest)
    reader = Reader(args.model_dir, args.device)
    manifest["tokenizer_class"] = type(reader.tokenizer).__name__
    manifest["chat_template"] = reader.tokenizer.chat_template
    write_json(manifest_path, manifest)
    if args.phase == "controls":
        controls(reader, data["calibration"], events, causal_tolerance)
    else:
        histories(reader, data["development"], events, completed)
    summary = analyze(events)
    write_json(args.output / "summary.json", summary)
    manifest["events_sha256"] = sha(events)
    manifest["elapsed_seconds"] = round(time.monotonic() - start, 3)
    manifest["resources"] = guard.read()
    if args.device == "cuda":
        manifest["resources"]["maximum_cuda_reserved_bytes"] = torch.cuda.max_memory_reserved()
    write_json(manifest_path, manifest)
    print(json.dumps({"output": str(args.output), "summary": summary}, indent=2))
    return 2 if args.phase == "controls" and not summary["passed"] else 0


if __name__ == "__main__":
    sys.exit(main())
