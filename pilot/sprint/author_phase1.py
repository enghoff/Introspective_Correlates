"""Phase 1 exploration material (docs/sprint-probe-first-v1.md): the 16 development-screen families of the family registry
in the P4 format that explore_histories.py and side_generated.py read.

Open material only. Each family keeps the graded census's start sentence as the ambiguous prefix and its two endings as
the clues (clue i supports sense i, matching the glosses' order). Investigator-authored additions, made before any 32B
output: two donor contexts per sense (sentences placed before the prefix that favour a sense without the target word),
a second clear anchor per sense beside the census's verification sentence, and two comprehension questions (the
glosses, and paraphrases taken from the census's high-overlap answers). Checks: the families are exactly the registry's
development-screen split (the census's glosses reword the registry's senses in the same order); donors never contain the target word or a word built on it;
anchors contain the word (or its plural); every
family has two clues, two donor groups of two and two anchor groups of two.
Run: python -B pilot/sprint/author_phase1.py  (writes pilot/sprint/phase1-material-v1.json)
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
GRADED = ROOT / "pilot/graded_contrast/material.json"
REGISTRY = ROOT / "pilot/registry/family-registry-v1.json"
OUT = ROOT / "pilot/sprint/phase1-material-v1.json"

# word: (sense-0 donors, sense-1 donors, extra sense-0 anchor, extra sense-1 anchor)
AUTHORED = {
    "drill": (["The workshop shelves were stacked with power tools and boxes of screws.",
               "The new shelves still needed holes in the plaster wall."],
              ["The fire alarm at the office was tested every month.",
               "Everyone had practised leaving the building by the stairs."],
              "He fitted a new bit to the drill and made a hole for the screw.",
              "During the fire drill, everyone lined up in the car park."),
    "tablet": (["His headache had been getting worse since lunch.",
                "The pharmacist had handed him a small box of painkillers."],
               ["His emails had been piling up all morning.",
                "He had downloaded a new app the night before."],
               "He took a tablet for his headache with a glass of water.",
               "She charged her tablet before the flight."),
    "kite": (["It was a windy afternoon, and the children had brought string and a toy to fly.",
              "Her brother had spent the morning gluing paper to a light wooden frame."],
             ["The birdwatchers had set up their binoculars by the hedge.",
              "A large bird of prey had been nesting in the woods nearby."],
             "The kite's long tail fluttered as it rose on the wind.",
             "A kite hovered over the meadow, hunting for mice."),
    "gum": (["She had bought a packet of mints and chewing sweets at the station.",
             "She had been chewing the same piece since breakfast."],
            ["Her back tooth had ached for days.",
             "The dentist had warned her about brushing too hard."],
            "She stuck a piece of gum under the desk.",
            "The gum around her tooth was red and swollen."),
    "lock": (["Someone had tried to break into the shed during the night.",
              "The front door had a new brass keyhole."],
             ["Her grandmother had kept a small envelope of baby hair.",
              "The old envelope held a curl of hair from long ago."],
             "The burglar picked the lock on the back door.",
             "A lock of hair fell across her forehead."),
    "pad": (["Scrubbing the floor on his knees had become painful.",
             "The skateboard shop sold elbow and knee protectors."],
            ["The lecture had gone on for three hours.",
             "He had run out of paper for his notes."],
            "The goalkeeper strapped a pad to each shin.",
            "He tore a page from the pad and wrote a note."),
    "buck": (["Deer had been grazing at the edge of the forest all week.",
              "The hunter had seen huge antlers through the trees."],
             ["His friend had borrowed money for pizza and never paid it back.",
              "He was saving every dollar he could."],
             "The buck lowered its antlers and charged.",
             "The coffee cost him a buck fifty."),
    "cape": (["The costume shop had hung a red velvet cloak by the door.",
              "She had been sewing a costume for the party."],
             ["The lighthouse could be seen far out on the coast.",
              "Ships had to sail around the rocky headland."],
             "The superhero's cape flapped in the wind.",
             "The fishing village lay on a windy cape at the end of the coast road."),
    "tick": (["The dog had been running through long grass all afternoon.",
              "The vet had warned about parasites in the woods."],
             ["The exam results had just been posted on the board.",
              "The teacher had marked each correct answer in red."],
             "The tick had burrowed into the deer's skin.",
             "She put a tick in the box to say yes."),
    "punch": (["The party had a large bowl of fruit drink on the table.",
               "Everyone had been filling their glasses from the bowl."],
              ["The two brothers had started a fight in the garden.",
               "One of them had swung his fist hard."],
              "The punch was served in a bowl with orange slices.",
              "The boxer ducked the punch and stepped back."),
    "bolt": (["A storm was rolling in over the hills.",
              "The thunder had been getting louder all evening."],
             ["The car wheel was held on by rusty metal fasteners.",
              "He had spent the morning working on the old car with a spanner."],
             "A bolt of lightning lit up the hills.",
             "The bolt held the two steel plates together."),
    "iris": (["The garden was full of purple flowers that had opened overnight.",
              "She had planted bulbs by the pond in spring."],
             ["The optician shone a light into her eye.",
              "Her eyes were green with tiny flecks of brown."],
             "The iris in the vase had deep purple petals.",
             "The iris controls how much light enters the eye."),
    "tank": (["The farm collected rainwater for the dry season.",
              "The water container was full to the brim."],
             ["The army had moved armoured vehicles towards the castle.",
              "Soldiers were waiting beside the heavy guns."],
             "The water tank on the roof was leaking.",
             "The tank rolled through the town with its gun raised."),
    "sage": (["The herb garden by the kitchen window needed watering.",
              "He was planning to cook a roast with fresh herbs."],
             ["The wise old man in the village gave advice to anyone who asked.",
              "He had a difficult decision to make about his future."],
             "The sage in the pot had soft grey leaves.",
             "The sage sat under the tree and answered the villagers' questions."),
    "lap": (["As a small child she had sat with her grandmother every evening.",
             "Her grandmother used to read to her with a blanket over their knees."],
            ["She had been training on the running track all season.",
             "The race had been the fastest she had ever run."],
            "The toddler fell asleep on his father's lap.",
            "The swimmer turned at the wall to begin the last lap."),
    "spade": (["The garden soil was hard after the dry summer.",
               "He wanted to dig up the potatoes before the frost."],
              ["The card game had come down to the last trick.",
               "He was holding a strong hand of cards."],
              "She leaned the spade against the shed after digging the bed.",
              "He led with a spade, and his partner followed suit."),
}


def sha(path):
    """SHA-256 of the file as LF bytes, so that Windows (CRLF) and Linux checkouts give the same digest."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def paraphrase(high):
    """The sense phrase of a high-overlap answer: the text after its first ' is ', without the final period."""
    if " is " not in high or not high.endswith("."):
        raise ValueError(f"unexpected answer shape: {high!r}")
    return high.split(" is ", 1)[1][:-1]


def build():
    graded = json.loads(GRADED.read_text(encoding="utf-8"))
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    split = registry["splits"]["development_screen"]
    senses = {x["family"]: x["senses"] for x in split}
    frames = {f["family"]: f for f in graded["frames"]}
    if not sorted(frames) == sorted(AUTHORED) == sorted(senses):
        raise ValueError("families differ from the development-screen split")
    families = []
    for word, (d0, d1, a0, a1) in AUTHORED.items():
        f = frames[word]
        stem = re.compile(rf"\b{re.escape(word)}\w*", re.IGNORECASE)
        for donor in d0 + d1:
            if stem.search(donor):
                raise ValueError(f"{word}: donor contains the target: {donor!r}")
        anchors = [[f["verify"]["a"], a0], [f["verify"]["b"], a1]]
        for group in anchors:
            for anchor in group:
                if not re.search(rf"\b{re.escape(word)}(s|es)?\b", anchor, re.IGNORECASE):
                    raise ValueError(f"{word}: anchor lacks the word: {anchor!r}")
        clues = [r["ending"].strip() for r in f["readings"]]
        glosses = f["verify"]["glosses"]
        families.append({
            "word": word, "prefix": f["start"], "clues": clues, "donors": [d0, d1], "anchors": anchors,
            "questions": [[f"Which sense of {word} fits the passage best?", glosses[0], glosses[1]],
                          [f"What is the {word} here?", paraphrase(f["readings"][0]["high"]),
                           paraphrase(f["readings"][1]["high"])]],
            "source": {"graded_frame": f["id"]}})
    return {"schema": "sprint-phase1-material-v1", "status": "open exploration material; not for validation",
            "sources_sha256": {"graded_material": sha(GRADED), "registry": sha(REGISTRY), "author": sha(__file__)},
            "development_screen": families}


def main():
    material = build()
    OUT.write_text(json.dumps(material, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"families": len(material["development_screen"]), "out": str(OUT.relative_to(ROOT)),
                      "sha256": sha(OUT)}))


if __name__ == "__main__":
    main()
