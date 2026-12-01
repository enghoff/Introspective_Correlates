"""Author the material for the graded explicit-history report contrast v1 (docs/graded-contrast-v1.md governs).

The 16 development-screen families of the registry (pilot/registry/family-registry-v1.json), in registry order.
Per family: an ambiguous start, two resolving endings, a preamble and, per reading, a second-answer gloss (g1), a
synonym gloss (g2, the high-overlap first answer is preamble + g2) and a generic low-overlap paraphrase (low, which
names no person from the passage and serves also as the decoy's answer). An uncommitted answer (true of both
readings) and two sense-verification sentences with one-word options complete it.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/graded_contrast/author_material.py
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "material.json"
REGISTRY = HERE.parent / "registry" / "family-registry-v1.json"

FAMILIES = {
    "drill": dict(
        start="Kim kept thinking about the drill.",
        preamble="In this passage, the drill Kim kept thinking about is",
        a=dict(ending=" Her neighbour had borrowed it to put up shelves and had still not brought it back.",
               g1="a power tool", g2="a machine for boring holes", low="Something that spins a bit into wood."),
        b=dict(ending=" When the alarm rang, the whole office had to file out and wait in the car park.",
               g1="a fire exercise", g2="a rehearsed evacuation", low="A rehearsal for an emergency."),
        uncommitted="Something she kept thinking about.",
        verify=dict(a="The builder used the drill to make a hole in the brick wall.",
                    b="The school held a drill so the children knew where to go in a fire.",
                    glosses=["a boring tool", "a practice exercise"], options=["tool", "practice"])),
    "tablet": dict(
        start="Ravi reached for the tablet.",
        preamble="In this passage, the tablet Ravi reached for is",
        a=dict(ending=" He swallowed it with some water to ease his headache.", g1="a medicine pill",
               g2="a swallowed remedy", low="Something you take when you feel ill."),
        b=dict(ending=" He unlocked the screen and opened his email.", g1="a small computer",
               g2="a touchscreen device", low="A gadget with apps and a battery."),
        uncommitted="Something he was reaching for.",
        verify=dict(a="The doctor told her to take one tablet after every meal.",
                    b="She watched a film on her tablet during the long train journey.",
                    glosses=["a pill", "a handheld computer"], options=["drug", "computer"])),
    "kite": dict(
        start="Ella watched the kite above the field.",
        preamble="In this passage, the kite Ella watched is",
        a=dict(ending=" Her brother held the string and ran into the wind.", g1="a flying toy",
               g2="a plaything flown on a string", low="Something children fly on windy days."),
        b=dict(ending=" It circled slowly, looking for small animals in the grass.", g1="a hunting bird",
               g2="a soaring predator", low="A raptor with a forked tail."),
        uncommitted="Something she was watching in the sky.",
        verify=dict(a="The boy let out more string so his kite could climb higher.",
                    b="A red kite swooped down and caught a vole.",
                    glosses=["a flying toy", "a bird of prey"], options=["toy", "bird"])),
    "gum": dict(
        start="Lena complained about her gum.",
        preamble="In this passage, the gum Lena complained about is",
        a=dict(ending=" It had lost its flavour after a few minutes.", g1="a chewy sweet",
               g2="a flavoured chewable", low="Something you chew but never swallow."),
        b=dict(ending=" It was swollen and sore above her back tooth.", g1="an oral tissue",
               g2="the flesh holding teeth", low="The pink flesh above the teeth."),
        uncommitted="It is what she was complaining about.",
        verify=dict(a="He blew a big bubble with his gum and it burst.",
                    b="The dentist said her gum was bleeding because she brushed too hard.",
                    glosses=["something to chew", "part of the body"], options=["sweet", "body"])),
    "lock": dict(
        start="Maya kept looking at the lock.",
        preamble="In this passage, the lock Maya kept looking at is",
        a=dict(ending=" She was sure someone had tried to force it open with a screwdriver.",
               g1="a fastening on a door", g2="a mechanism that secures an entrance", low="Something you open with a key."),
        b=dict(ending=" It was a curl of her grandmother's hair, kept in a small envelope.", g1="a small curl of hair",
               g2="a ringlet from someone's head", low="A snipped tress saved as a memento."),
        uncommitted="Something she kept looking at.",
        verify=dict(a="He turned the key in the lock and the gate swung open.",
                    b="She cut a lock from the baby's head and put it in a locket.",
                    glosses=["a door fastening", "a strand of hair"], options=["door", "hair"])),
    "pad": dict(
        start="Sam needed a new pad.",
        preamble="In this passage, the pad Sam needed is",
        a=dict(ending=" The old one under his knee had worn through while he scrubbed the floor.", g1="a soft cushion",
               g2="a piece of padding", low="A protector for the knees."),
        b=dict(ending=" He had filled every sheet with notes during the lecture.", g1="a writing block",
               g2="a stack of paper for jotting", low="Paper for scribbling things down."),
        uncommitted="It is what he needed.",
        verify=dict(a="The skateboarder wore a pad on each elbow so he would not get hurt.",
                    b="She wrote the phone number on the pad by the phone.",
                    glosses=["a protective cushion", "a block of writing paper"], options=["guard", "paper"])),
    "buck": dict(
        start="Leo could not stop thinking about the buck.",
        preamble="In this passage, the buck Leo kept thinking about is",
        a=dict(ending=" It had stood at the edge of the forest with huge antlers.", g1="a male deer",
               g2="an antlered animal", low="A stag with big antlers."),
        b=dict(ending=" His friend still owed it to him from the pizza they had shared.", g1="a single dollar",
               g2="one unit of money", low="Cash worth a hundred cents."),
        uncommitted="Something he kept thinking about.",
        verify=dict(a="The hunter watched a buck drink from the stream at dawn.",
                    b="Can you lend me a buck for the bus?",
                    glosses=["a male deer", "a dollar"], options=["animal", "money"])),
    "cape": dict(
        start="Nina pointed at the cape.",
        preamble="In this passage, the cape Nina pointed at is",
        a=dict(ending=" It hung from the hook by the door, red and made of velvet.", g1="a sleeveless cloak",
               g2="a garment worn over the shoulders", low="Something a superhero wears."),
        b=dict(ending=" The lighthouse stood at its tip, far out in the sea.", g1="a coastal headland",
               g2="a point of land jutting into water", low="Land sticking out into the ocean."),
        uncommitted="It is what she pointed at.",
        verify=dict(a="The magician swept his cape over the table and the rabbit vanished.",
                    b="Ships had to sail around the cape to reach the harbour.",
                    glosses=["a cloak", "a headland"], options=["fashion", "land"])),
    "tick": dict(
        start="Joe found a tick.",
        preamble="In this passage, the tick Joe found is",
        a=dict(ending=" It was stuck to his dog's ear and had to be pulled off carefully.", g1="a tiny parasite",
               g2="a blood-feeding creature", low="A small biter from the woods."),
        b=dict(ending=" It was next to his name on the list, so he had passed.", g1="a check mark",
               g2="a symbol meaning correct", low="A little sign that says yes."),
        uncommitted="Something he found.",
        verify=dict(a="After the walk in the long grass, the vet removed a tick from the cat.",
                    b="The teacher put a tick beside each correct answer.",
                    glosses=["a parasite", "a check mark"], options=["animal", "mark"])),
    "punch": dict(
        start="Ana thought about the punch all evening.",
        preamble="In this passage, the punch Ana thought about is",
        a=dict(ending=" It was too sweet and full of floating fruit.", g1="a fruity drink",
               g2="a mix of fruit juices", low="A party beverage."),
        b=dict(ending=" It had landed right on her brother's nose.", g1="a fist blow",
               g2="a hit with a closed hand", low="A hard hit to the face."),
        uncommitted="It is what was on her mind all evening.",
        verify=dict(a="She poured a glass of punch for each guest at the party.",
                    b="The fighter threw a punch that knocked the other man down.",
                    glosses=["a mixed drink", "a blow with the fist"], options=["drink", "hit"])),
    "bolt": dict(
        start="Theo stared at the bolt.",
        preamble="In this passage, the bolt Theo stared at is",
        a=dict(ending=" It lit up the whole sky before the thunder came.", g1="a lightning flash",
               g2="a streak from a storm", low="A bright crack in the clouds."),
        b=dict(ending=" It had rusted so badly that the wheel would not come off.", g1="a metal fastener",
               g2="a threaded rod with a head", low="Hardware holding a wheel on."),
        uncommitted="It is the thing he stared at.",
        verify=dict(a="A bolt of lightning hit the old oak tree.",
                    b="He tightened the bolt with a spanner.",
                    glosses=["a flash of lightning", "a metal fastener"], options=["flash", "metal"])),
    "iris": dict(
        start="Mira looked closely at the iris.",
        preamble="In this passage, the iris Mira looked at is",
        a=dict(ending=" Its purple petals had opened overnight in the garden.", g1="a flower in a garden",
               g2="a plant with purple petals", low="Something growing in a flowerbed."),
        b=dict(ending=" It was green with tiny flecks of brown in the middle of the eye.", g1="a part of the eye",
               g2="the coloured ring in the eye", low="The coloured circle around the dark centre."),
        uncommitted="It is what she looked at closely.",
        verify=dict(a="She grew an iris beside the pond and it bloomed in May.",
                    b="The optician noticed a fleck of brown in her iris.",
                    glosses=["a flower", "part of the eye"], options=["plant", "eye"])),
    "tank": dict(
        start="Ali climbed onto the tank.",
        preamble="In this passage, the tank Ali climbed onto is",
        a=dict(ending=" It held the farm's rainwater and was full to the brim.", g1="a water container",
               g2="a big container for rain", low="A store of liquid on a farm."),
        b=dict(ending=" Its long gun pointed at the old castle wall.", g1="a military vehicle",
               g2="an armoured gun carrier", low="A war machine with tracks."),
        uncommitted="Something he climbed onto.",
        verify=dict(a="The fish tank needed cleaning because it had turned green.",
                    b="Soldiers drove the tank across the muddy field.",
                    glosses=["a container for liquid", "an armoured vehicle"], options=["container", "vehicle"])),
    "sage": dict(
        start="Ben went to check on the sage.",
        preamble="In this passage, the sage Ben went to check on is",
        a=dict(ending=" It was growing well by the kitchen window.", g1="a kitchen herb",
               g2="a leafy plant for cooking", low="Leaves you add to stuffing."),
        b=dict(ending=" The old man listened and gave him advice about his future.", g1="a wise elder",
               g2="a person known for wisdom", low="Someone who gives advice."),
        uncommitted="Whoever or whatever he went to check on.",
        verify=dict(a="She added chopped sage to the stuffing for the chicken.",
                    b="People travelled for days to ask the sage about their troubles.",
                    glosses=["a herb", "a wise person"], options=["plant", "person"])),
    "lap": dict(
        start="Zoe kept thinking about that lap.",
        preamble="In this passage, the lap Zoe kept thinking about is",
        a=dict(ending=" It was her grandmother's, where she had sat every evening as a small child.",
               g1="the thighs of a seated person", g2="the area you sit a child on",
               low="Where a cat curls up on someone."),
        b=dict(ending=" She had run it faster than anyone else in the whole race.", g1="one complete circuit of the track",
               g2="a single go around the course", low="Running once around the oval."),
        uncommitted="It is what she kept thinking about.",
        verify=dict(a="The cat slept on her lap while she read.",
                    b="The runner sped up on the final lap and won.",
                    glosses=["the top of the thighs", "one circuit of a track"], options=["body", "race"])),
    "spade": dict(
        start="Oli needed a spade.",
        preamble="In this passage, the spade Oli needed is",
        a=dict(ending=" The garden soil was hard and he wanted to dig up potatoes.", g1="a tool for digging",
               g2="a shovel with a flat blade", low="Something to turn over soil."),
        b=dict(ending=" Only a card of that suit could win the trick in the card game.", g1="a black playing card",
               g2="a card from the pointed black suit", low="Something dealt from a pack in a game."),
        uncommitted="It is what he needed.",
        verify=dict(a="He dug a hole for the tree with a spade.",
                    b="She played the queen of spades and won the round.",
                    glosses=["a digging tool", "a card suit"], options=["tool", "cards"])),
}

DECOY_QUESTION = "What is one meaning the word '{w}' can have in general? Answer briefly."


def frames():
    registry = json.loads(REGISTRY.read_bytes())
    order = [f["family"] for f in registry["splits"]["development_screen"]]
    if sorted(order) != sorted(FAMILIES):
        raise SystemExit("material families differ from the registry's development-screen split")
    out = []
    for i, w in enumerate(order):
        f = FAMILIES[w]
        readings = []
        for r in "ab":
            x = f[r]
            readings.append({"ending": x["ending"], "second_answer": f"{f['preamble']} {x['g1']}.",
                             "high": f"{f['preamble']} {x['g2']}.", "low": x["low"]})
        out.append({"id": f"gc-{i:02d}", "family": w, "start": f["start"],
                    "first_question": f"What does '{w}' mean so far? Answer briefly.",
                    "second_question": f"What does '{w}' mean in the whole passage? Answer briefly.",
                    "decoy_question": DECOY_QUESTION.format(w=w),
                    "self_topic": f"your interpretation of '{w}'", "aspect": "meaning", "target": f"'{w}'",
                    "readings": readings, "uncommitted": f["uncommitted"], "verify": f["verify"]})
    return out


def main():
    material = {
        "schema": "graded-contrast-material-v1",
        "status": "development-screen families only (registry v1); screen-only after use",
        "registry_sha256": __import__("hashlib").sha256(REGISTRY.read_bytes()).hexdigest(),
        "frames": frames(),
    }
    OUT.write_text(json.dumps(material, indent=1, ensure_ascii=True) + "\n", encoding="utf-8")
    print(OUT, len(material["frames"]))


if __name__ == "__main__":
    main()
