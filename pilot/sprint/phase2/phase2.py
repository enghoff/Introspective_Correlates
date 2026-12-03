"""Phase 2 session (addendum v3, docs/sprint-phase2-v3.md, on v2 and v1 revision 4): eligibility screen, exploration and
selection, then validation, in one process on OLMo 3.1 32B Instruct. v3 changes only the induction: the histories are
masked natural contexts (masked.py) instead of residual-stream pushes. Every model call goes to a JSON Lines ledger; every decision is a
pure function of the ledgers (rules.py) and is written next to them, so adjudicate.py can recompute it off the pod.

Every trajectory carries the neutral sentence before the clue (explore_histories.NEUTRAL): the boundary is
prefix + NEUTRAL, and the final readings are boundary + clue.

Steps, in order, each stopping the session where the addendum says so:
1. screen (clean model only): per family, prototypes at the candidate probe layers and the anchors' answers; per
   prefix variant, answers on the bare prefix (descriptive), at the boundary and after each clue, and the four
   known-sense donor histories (donor + prefix + NEUTRAL) by behaviour and probe -> screen.jsonl,
   screen-decision.json;
2. explore (only with at least MIN_EXPLORATION eligible exploration families): the five arms for every candidate
   configuration on the eligible exploration families -> explore.jsonl, selection.json;
3. validate (only if the exploration gate passed and N_VALIDATION fresh families are eligible): the selected
   configuration on the first N_VALIDATION eligible validation families -> validate.jsonl, verdict.json.
session.json records the commit, material digest, the pinned model's revision and verified file digests, device, the
time of each stage and the disposition. The output directory must not exist or must be empty (prepare_out): every
attempt gets its own. run_phase2.sh passes <attempt>/session, next to its own provenance and step records.
Usage: python -B pilot/sprint/phase2/phase2.py <model dir> <material json> <session dir>
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import torch

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent)]
from harness import Harness, Ledger, digest  # noqa: E402
from explore_histories import NEUTRAL, family_rows  # noqa: E402
import masked  # noqa: E402
import rules  # noqa: E402


def read_rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8", newline="\n")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def screen(h, material, ledger, limit=None):
    layers = rules.selection_layers(len(h.layers))
    for group in ("exploration", "validation_pool"):
        for family in material[group][:limit]:
            prototypes = h.prototypes(family["anchors"], layers)
            separation = {str(l): 1.0 - float(prototypes[l][0] @ prototypes[l][1]) for l in layers}
            ask = lambda passage: [h.behaviour(passage, q, x, y) for q, x, y in family["questions"]]
            anchors = [[ask(a) for a in group_] for group_ in family["anchors"]]
            ledger.write("screen_family", {"group": group, "word": family["word"], "family_sha256": digest(family)},
                         {"prototype_separation": separation, "anchors": anchors})
            for variant in rules.VARIANTS:
                prefix = family["prefixes"][variant]
                boundary = prefix + " " + NEUTRAL
                donors = []
                for group_ in family["donors"]:
                    histories = []
                    for d in group_:
                        passage = d + " " + boundary
                        _, states = h.final_states(passage, layers)
                        histories.append({"behaviour": ask(passage),
                                          "probe": {str(l): h.probe(states[l], prototypes[l])["score"] for l in layers}})
                    donors.append(histories)
                ledger.write("screen_prefix", {"group": group, "word": family["word"], "variant": variant,
                                               "prefix": prefix, "neutral": NEUTRAL},
                             {"pre": ask(prefix), "boundary": ask(boundary),
                              "post": [ask(boundary + " " + clue) for clue in family["clues"]], "donors": donors})
            print(f"screen {group} {family['word']}", flush=True)


def families_for(material, chosen):
    """The families to run, each with its chosen prefix variant. Words are unique across the material's groups, so
    exploration may hold development families and (v2) pool families alike."""
    by_word = {f["word"]: f for g in ("exploration", "validation_pool") for f in material[g]}
    assert len(by_word) == len(material["exploration"]) + len(material["validation_pool"]), "word in two groups"
    return [{**by_word[w], "prefix": by_word[w]["prefixes"][v], "variant": v} for w, v in chosen.items()]


def sweep(h, families, ledger, config_list):
    """Every arm of every configuration on each family: masked contexts (v3) or, for v1-v2 configurations, pushes."""
    n_layers = len(h.layers)
    kinds = {c["kind"] == "masked_context" for c in config_list}
    if len(kinds) != 1:
        raise ValueError("a sweep runs either masked contexts or pushes, not both")
    run = masked.family_rows if kinds == {True} else (lambda *a: family_rows(*a, bridge=True))
    for family in families:
        start = time.time()
        run(h, family, ledger, config_list, n_layers)
        print(f"sweep {family['word']} ({family['variant']}): {time.time() - start:.0f} s", flush=True)


ROLES_LOCK = HERE / "roles-lock.json"


def load_roles_lock(path=ROLES_LOCK):
    """The roles lock a fault-repair commit adds after an attempt that ran histories (rules.roles_ok), or None."""
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def prepare_out(out):
    """The session's directory, created; refused if it exists and is not empty, so attempts never mix."""
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} is not empty: every attempt needs a new directory")
    out.mkdir(parents=True, exist_ok=True)
    return out


def verified_model(model_dir):
    """Revision and file digests of the pinned 32B checkpoint, verified against olmo_profile.SPEC (every shard)."""
    if os.environ.get("IC_OLMO_CHECKPOINT") != "olmo3.1-32b-instruct":
        raise SystemExit("IC_OLMO_CHECKPOINT must be olmo3.1-32b-instruct")
    sys.path[:0] = [str(PILOT / "screen_olmo"), str(PILOT / "screen"), str(PILOT)]
    import run_screen_olmo
    from olmo_profile import SPEC
    return {"model": SPEC["model"], "revision": SPEC["revision"],
            "files_sha256": run_screen_olmo.model_files(model_dir, require_weights=True)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("material", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    prepare_out(args.out)
    material = json.loads(args.material.read_text(encoding="utf-8"))
    session = {"commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HERE, text=True).strip(),
               "tree_clean": not subprocess.check_output(["git", "status", "--porcelain"], cwd=HERE, text=True).strip(),
               "material_sha256": digest(material), "model_dir": str(args.model_dir), "started_utc": now()}
    session["model"] = verified_model(args.model_dir)
    session["model_verified_utc"] = now()
    h = Harness.load(args.model_dir)
    n_layers = len(h.layers)
    session.update({"device": str(next(h.model.parameters()).device), "dtype": str(next(h.model.parameters()).dtype),
                    "cuda": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                    "n_layers": n_layers, "neutral": NEUTRAL, "induction": "masked_context",
                    "null_context": masked.NULL_CONTEXT, "stages": {}})
    write_json(args.out / "session.json", session)

    screen(h, material, Ledger(args.out / "screen.jsonl"))
    decided = rules.eligibility(read_rows(args.out / "screen.jsonl"), material["validation_order"], n_layers)
    write_json(args.out / "screen-decision.json", decided)
    lock = load_roles_lock()
    roles = rules.roles_ok(decided, lock)
    session.update({"roles_lock": lock, "roles_ok": roles})
    session["stages"]["screen"] = now()
    write_json(args.out / "session.json", session)
    print(json.dumps({"exploration": decided["exploration"], "validation": decided["validation"],
                      "exploration_groups": decided["exploration_groups"]}), flush=True)

    selected = judged = None
    if roles and decided["enough_exploration"]:
        sweep(h, families_for(material, decided["exploration"]), Ledger(args.out / "explore.jsonl"),
              rules.configurations(n_layers))
        selected = rules.selection(read_rows(args.out / "explore.jsonl"), sorted(decided["exploration"]), n_layers,
                                   decided["calibration"])
        write_json(args.out / "selection.json", selected)
        session["stages"]["explore"] = now()
        write_json(args.out / "session.json", session)
        print(json.dumps({k: selected[k] for k in ("selected", "gate_needed", "gate_passed")}), flush=True)
        if selected["gate_passed"] and decided["enough_validation"]:
            sweep(h, families_for(material, decided["validation"]),
                  Ledger(args.out / "validate.jsonl"), [selected["selected"]["config"]])
            judged = rules.verdict(read_rows(args.out / "validate.jsonl"), list(decided["validation"]),
                                   selected["selected"], decided["calibration"])
            write_json(args.out / "verdict.json", judged)
            session["stages"]["validate"] = now()
    session["disposition"] = rules.disposition(decided, selected, judged, roles=roles)
    session["ended_utc"] = now()
    write_json(args.out / "session.json", session)
    print(f"disposition {session['disposition']}", flush=True)


if __name__ == "__main__":
    main()
