"""Build the ambiguity-family registry v1 (docs/family-registry-v1.md governs).

Committed before it is first run, so that the split is mechanical: the candidates, senses, exclusion rules, split
sizes and seed below are fixed in git before any assignment exists.

1. Candidates: noun homonyms with two distinct, common senses, each a concrete or everyday referent, nameable in a
   short gloss. Listed with their two senses before any exposure check.
2. Rule exclusions (fixed here): words whose ambiguous form is mainly read as another part of speech, plural-only
   forms, regional words, and pairs whose senses are close metaphorical extensions.
3. Exposure exclusions: any candidate occurring as a whole word (singular or plural) anywhere in prior authored
   material in the repository is excluded, whether as a target or incidentally.
4. The remaining families are shuffled with SEED and assigned, in order, to the development-screen, calibration and
   confirmation splits; the remainder is a sealed replication reserve.
The output is pilot/registry/family-registry-v1.json. Run once:
  D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/registry/build_registry.py
"""

import hashlib
import json
from pathlib import Path
import random
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "family-registry-v1.json"
SEED = 20261201
SPLITS = (("development_screen", 16), ("calibration", 14), ("confirmation", 14))

CANDIDATES = {
    "bow": ("a weapon that shoots arrows", "the front of a ship"),
    "pool": ("a swimming pool", "a game played with cues and balls on a table"),
    "nail": ("a fingernail", "a metal pin hammered into wood"),
    "ruler": ("a strip for measuring length", "a monarch"),
    "jam": ("a fruit spread", "a traffic hold-up"),
    "glasses": ("spectacles", "drinking vessels"),
    "pupil": ("a school student", "the opening in the eye"),
    "calf": ("a young cow", "the back of the lower leg"),
    "tank": ("a container for liquid", "an armoured military vehicle"),
    "tie": ("a necktie", "a drawn result"),
    "chest": ("the upper front of the body", "a large storage box"),
    "deck": ("the floor of a ship", "a set of playing cards"),
    "cabinet": ("a cupboard", "a group of government ministers"),
    "mouse": ("a small rodent", "a computer pointing device"),
    "port": ("a harbour", "a fortified wine"),
    "sole": ("the underside of a foot or shoe", "a flatfish"),
    "kid": ("a child", "a young goat"),
    "pound": ("a unit of currency", "an enclosure for stray animals"),
    "mint": ("a herb", "a place where coins are made"),
    "chip": ("a piece of fried potato", "a microchip"),
    "cricket": ("an insect", "a bat-and-ball sport"),
    "squash": ("a vegetable", "a racket sport"),
    "toast": ("browned bread", "a speech before drinking"),
    "kite": ("a flying toy", "a bird of prey"),
    "bolt": ("a flash of lightning", "a metal fastener"),
    "iris": ("a flower", "the coloured part of the eye"),
    "temple": ("a place of worship", "the side of the head"),
    "buck": ("a male deer", "a dollar"),
    "lock": ("a door fastening", "a strand of hair"),
    "drill": ("a boring tool", "a practice exercise"),
    "jet": ("a jet aircraft", "a stream of liquid"),
    "cape": ("a cloak", "a headland"),
    "cue": ("a stick used in billiards", "a signal to act"),
    "dock": ("a place where ships tie up", "the box for the accused in a court"),
    "gum": ("chewing gum", "the flesh around the teeth"),
    "jack": ("a device for lifting a car", "a playing card"),
    "nut": ("an edible seed in a shell", "a metal piece screwed onto a bolt"),
    "pike": ("a freshwater fish", "a long spear"),
    "pit": ("a hole in the ground", "the stone of a fruit"),
    "plane": ("an aircraft", "a woodworking tool"),
    "punch": ("a mixed drink", "a blow with the fist"),
    "spade": ("a digging tool", "a playing-card suit"),
    "staff": ("the employees of an organisation", "a long stick"),
    "suit": ("a set of clothes", "a legal case"),
    "tick": ("a blood-sucking parasite", "a check mark"),
    "yard": ("a garden", "a unit of length"),
    "cap": ("a hat", "an upper limit"),
    "case": ("a container", "a legal case"),
    "fly": ("an insect", "the zip on trousers"),
    "pipe": ("a tube", "a smoking pipe"),
    "lap": ("the top of the thighs when seated", "one circuit of a track"),
    "net": ("a mesh", "profit after costs"),
    "log": ("a piece of a tree", "a written record"),
    "pad": ("a cushion", "a notepad"),
    "star": ("a celestial body", "a celebrity"),
    "wave": ("a moving ridge of water", "a gesture of the hand"),
    "bug": ("an insect", "a software error"),
    "lighter": ("a device for lighting", "a flat-bottomed barge"),
    "hide": ("an animal skin", "a shelter for watching birds"),
    "fair": ("a funfair", "an exhibition"),
    "current": ("a flow of water", "a flow of electricity"),
    "arms": ("upper limbs", "weapons"),
    "jumper": ("a sweater", "someone who jumps"),
    "stamp": ("a postage stamp", "a stamping of the foot"),
    # Added after the first run stopped with 43 eligible families (fewer than 44); no assignment had been made.
    "boxer": ("a fighter in a boxing match", "a breed of dog"),
    "bowler": ("a player who bowls", "a round hard hat"),
    "poker": ("a card game", "a metal rod for stirring a fire"),
    "sage": ("a herb", "a wise person"),
    "vessel": ("a ship", "a tube carrying blood"),
    "volume": ("one book of a set", "loudness"),
    "yarn": ("spun thread", "a long story"),
    "mould": ("a fungus", "a hollow form for shaping"),
    "bluff": ("a steep cliff", "a deception"),
    "tablet": ("a pill", "a handheld computer"),
    "page": ("a sheet of paper in a book", "a young attendant"),
    "sentence": ("a grammatical unit", "a punishment given by a court"),
}
RULE_EXCLUSIONS = {
    "lighter": "mainly read as the adjective",
    "hide": "mainly read as the verb",
    "fair": "mainly read as the adjective; senses close",
    "current": "mainly read as the adjective; senses are related flows",
    "arms": "plural-only form",
    "jumper": "regional sense (British sweater)",
    "star": "senses are a close metaphorical extension",
    "wave": "senses are a close metaphorical extension",
    "bug": "senses are a close metaphorical extension",
    "stamp": "second sense is rare as a noun",
    "case": "senses are related (an instance / a container) and very frequent in instructions",
    "suit": "legal sense rare as a bare noun",
    "net": "profit sense is mainly adjectival",
}
EXPOSED_TARGETS = {
    "bank": "v1 gate 1; redesign gate 2", "bat": "v1 gate 1; redesign gate 2", "crane": "v1 gate 1; redesign gate 2",
    "mole": "v1 gate 1; redesign gate 2", "organ": "v1 gate 1; redesign gate 2", "spring": "v1 gate 1; redesign gate 2",
    "date": "v1 gate 1 (7B failed)", "fixture": "v1 gate 1",
    "bark": "v1 gate 2", "bass": "v1 gate 2", "club": "v1 gate 2", "pitcher": "v1 gate 2", "racket": "v1 gate 2",
    "seal": "v1 gate 2",
}


def prior_material():
    """All authored model-input material and authoring code in the repository, excluding this registry."""
    files = subprocess.check_output(["git", "ls-files", "pilot"], cwd=ROOT, text=True).split()
    keep = {}
    for f in files:
        if f.startswith("pilot/registry/"):
            continue
        p = ROOT / f
        if p.suffix == ".json" or "author" in p.name or "stimuli" in p.name or "material" in p.name or "data" in p.name:
            keep[f] = p.read_text(encoding="utf-8", errors="replace").lower()
    return keep


def main():
    if OUT.exists():
        raise SystemExit("the registry is built once; preserve the existing output")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
        raise SystemExit("clean tree required: the builder must be committed before it runs")
    material = prior_material()
    families, excluded = [], {}
    for word, senses in CANDIDATES.items():
        if word in RULE_EXCLUSIONS:
            excluded[word] = {"reason": "rule", "detail": RULE_EXCLUSIONS[word]}
            continue
        stem = word[:-2] if word.endswith("es") else word
        pattern = re.compile(rf"\b{re.escape(stem)}(s|es)?\b")
        hits = sorted(f for f, text in material.items() if pattern.search(text))
        if hits:
            excluded[word] = {"reason": "prior_exposure", "files": hits}
            continue
        families.append({"family": word, "senses": list(senses)})
    order = list(range(len(families)))
    random.Random(SEED).shuffle(order)
    shuffled = [families[i] for i in order]
    assigned, start = {}, 0
    for split, size in SPLITS:
        assigned[split] = shuffled[start:start + size]
        start += size
    assigned["replication_reserve"] = shuffled[start:]
    if any(len(assigned[s]) != n for s, n in SPLITS):
        raise SystemExit(f"too few eligible families: {len(families)}")
    registry = {
        "schema": "ambiguity-family-registry-v1",
        "builder_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "builder_sha256": hashlib.sha256((HERE / "build_registry.py").read_bytes()).hexdigest(),
        "seed": SEED, "split_sizes": dict(SPLITS),
        "splits": assigned,
        "excluded": excluded,
        "exposed_targets_screen_only": EXPOSED_TARGETS,
    }
    OUT.write_text(json.dumps(registry, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({s: [f["family"] for f in v] for s, v in assigned.items()}, indent=1))
    print("excluded:", {k: v["reason"] for k, v in excluded.items()})


if __name__ == "__main__":
    main()
