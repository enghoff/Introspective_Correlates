"""Phase 2 session (docs/sprint-phase2-v1.md): eligibility screen, exploration and selection, then validation, in one
process on OLMo 3.1 32B Instruct. Every model call goes to a JSON Lines ledger; every decision is a pure function of
the ledgers (rules.py) and is written next to them, so adjudicate.py can recompute it off the pod.

Steps, in order, each stopping the session where the addendum says so:
1. screen: per family, prototypes and anchor answers; per prefix variant, clean answers on the bare prefix and after
   each clue (no intervention) -> screen.jsonl, screen-decision.json;
2. explore (only with at least MIN_EXPLORATION eligible exploration families): the sweep's five arms for every
   candidate configuration on the eligible exploration families, with the neutral-sentence reading -> explore.jsonl,
   selection.json;
3. validate (only if the exploration gate passed and N_VALIDATION fresh families are eligible): the selected
   configuration on the first N_VALIDATION eligible validation families -> validate.jsonl, verdict.json.
session.json records the commit, material digest, model directory, device and the disposition.
Usage: python -B pilot/sprint/phase2/phase2.py <model dir> <material json> <out dir> [--limit N]  (--limit: tests only)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

import torch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from harness import Harness, Ledger, digest  # noqa: E402
from explore_histories import family_rows  # noqa: E402
import rules  # noqa: E402


def read_rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8", newline="\n")


def screen(h, material, ledger, limit=None):
    layers = rules.selection_layers(len(h.layers))
    for group in ("exploration", "validation_pool"):
        for family in material[group][:limit]:
            prototypes = h.prototypes(family["anchors"], layers)
            separation = {str(l): 1.0 - float(prototypes[l][0] @ prototypes[l][1]) for l in layers}
            anchors = [[[h.behaviour(a, q, x, y) for q, x, y in family["questions"]] for a in group_]
                       for group_ in family["anchors"]]
            ledger.write("screen_family", {"group": group, "word": family["word"], "family_sha256": digest(family)},
                         {"prototype_separation": separation, "anchors": anchors})
            for variant in rules.VARIANTS:
                prefix = family["prefixes"][variant]
                pre = [h.behaviour(prefix, q, x, y) for q, x, y in family["questions"]]
                post = [[h.behaviour(prefix + " " + clue, q, x, y) for q, x, y in family["questions"]]
                        for clue in family["clues"]]
                ledger.write("screen_prefix", {"group": group, "word": family["word"], "variant": variant,
                                               "prefix": prefix}, {"pre": pre, "post": post})
            print(f"screen {group} {family['word']}", flush=True)


def families_for(material, group, chosen):
    by_word = {f["word"]: f for f in material[group]}
    return [{**by_word[w], "prefix": by_word[w]["prefixes"][v], "variant": v} for w, v in chosen.items()]


def sweep(h, families, ledger, config_list):
    n_layers = len(h.layers)
    for family in families:
        start = time.time()
        family_rows(h, family, ledger, config_list, n_layers, neutral=True)
        print(f"sweep {family['word']} ({family['variant']}): {time.time() - start:.0f} s", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("material", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--limit", type=int, default=None, help="families per group; software tests only")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    material = json.loads(args.material.read_text(encoding="utf-8"))
    h = Harness.load(args.model_dir)
    session = {"commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HERE, text=True).strip(),
               "material_sha256": digest(material), "model_dir": str(args.model_dir),
               "device": str(next(h.model.parameters()).device), "dtype": str(next(h.model.parameters()).dtype),
               "cuda": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
               "n_layers": len(h.layers), "limit": args.limit, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    write_json(args.out / "session.json", session)
    n_layers = len(h.layers)

    screen(h, material, Ledger(args.out / "screen.jsonl"), args.limit)
    decided = rules.eligibility(read_rows(args.out / "screen.jsonl"), material["validation_order"], n_layers)
    write_json(args.out / "screen-decision.json", decided)
    print(json.dumps({"exploration": decided["exploration"], "validation": decided["validation"],
                      "reserve": decided["reserve"]}), flush=True)

    selected = judged = None
    if decided["enough_exploration"]:
        sweep(h, families_for(material, "exploration", decided["exploration"]), Ledger(args.out / "explore.jsonl"),
              rules.configurations(n_layers))
        selected = rules.selection(read_rows(args.out / "explore.jsonl"), sorted(decided["exploration"]), n_layers)
        write_json(args.out / "selection.json", selected)
        print(json.dumps({k: selected[k] for k in ("selected", "gate_needed", "gate_passed")}), flush=True)
        if selected["gate_passed"] and decided["enough_validation"]:
            sweep(h, families_for(material, "validation_pool", decided["validation"]),
                  Ledger(args.out / "validate.jsonl"), [selected["selected"]["config"]])
            judged = rules.verdict(read_rows(args.out / "validate.jsonl"), list(decided["validation"]),
                                   selected["selected"])
            write_json(args.out / "verdict.json", judged)
    session["disposition"] = rules.disposition(decided, selected, judged)
    session["ended_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    write_json(args.out / "session.json", session)
    print(f"disposition {session['disposition']}", flush=True)


if __name__ == "__main__":
    main()
