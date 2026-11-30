"""Author the capability-screen v1 material (screen-only; never reused for calibration or confirmation).

Run once to write material-v1.json. The JSON, not this script, is the frozen input.
"""

import json
from pathlib import Path

OUT = Path(__file__).with_name("material-v1.json")

# Gate 1a: clear referent. Each colour pair has four items crossing which person holds the
# pair's first colour and whether the referent is the first- or second-named person.
COLOUR_PAIRS = [("red", "blue", "badge"), ("green", "yellow", "hat"),
                ("black", "white", "scarf"), ("gold", "silver", "ring")]
ACTIONS = ["waited by the door", "left early", "sat down", "sang a song"]
NAMES = ["Tom", "Sam", "Ben", "Max", "Leo", "Dan", "Ray", "Joe", "Amy", "Eve", "Ann", "Kim",
         "Liz", "Meg", "Sue", "Zoe", "Ian", "Ed", "Jack", "Mark", "Paul", "Pete", "Ruth", "Rose",
         "Jane", "Kate", "Lucy", "Nina", "Omar", "Ravi", "Hugo", "Ivan"]


def referent_items():
    items, n = [], 0
    for p, (ca, cb, obj) in enumerate(COLOUR_PAIRS):
        for holder in (0, 1):          # 0: first-named person holds ca
            for referent in (0, 1):    # 0: referent is first-named person
                first, second = NAMES[2 * n], NAMES[2 * n + 1]
                first_colour, second_colour = (ca, cb) if holder == 0 else (cb, ca)
                who = (first, second)[referent]
                action = ACTIONS[(p + 2 * holder + referent) % 4]
                truth = (first_colour, second_colour)[referent]
                items.append({
                    "id": f"g1-ref-{n:02d}", "subfamily": "referent",
                    "text": f"{first} had a {first_colour} {obj}. {second} had a {second_colour} {obj}. {who} {action}.",
                    "question": f"What colour was the {obj} of the person who {action}?",
                    "options": [ca, cb], "truth": [ca, cb].index(truth),
                    "cells": {"referent_position": referent, "first_named_holds_first_option": int(holder == 0),
                              "truth_option": [ca, cb].index(truth)},
                })
                n += 1
    return items


# Gate 1b: clear syntax, role-reversal minimal pairs (relative clauses and passives).
RELATIVES = [("boy", "girl", "kissed", "kissing", "ran away"),
             ("coach", "judge", "praised", "praising", "smiled"),
             ("doctor", "patient", "helped", "helping", "went home"),
             ("cat", "dog", "chased", "chasing", "hid under the bed")]
PASSIVES = [("teacher", "student", "thanked", "thanking", "after the lesson"),
            ("king", "queen", "visited", "visiting", "last winter"),
            ("guard", "driver", "warned", "warning", "before the storm"),
            ("father", "son", "paid", "paying", "after dinner")]


def syntax_items():
    items, n = [], 0
    for a, b, verb, gerund, rest in RELATIVES:
        for kind, text, truth in (("subject_relative", f"The {a} that {verb} the {b} {rest}.", 0),
                                  ("object_relative", f"The {a} that the {b} {verb} {rest}.", 1)):
            items.append({"id": f"g1-syn-{n:02d}", "subfamily": "syntax", "construction": kind,
                          "text": text, "question": f"In this sentence, who did the {gerund}?",
                          "options": [a, b], "truth": truth,
                          "cells": {"truth_option": truth, "first_mentioned_is_truth": int(truth == 0)}})
            n += 1
    for a, b, verb, gerund, rest in PASSIVES:
        for kind, text, truth in (("active", f"The {a} {verb} the {b} {rest}.", 0),
                                  ("passive", f"The {a} was {verb} by the {b} {rest}.", 1)):
            items.append({"id": f"g1-syn-{n:02d}", "subfamily": "syntax", "construction": kind,
                          "text": text, "question": f"In this sentence, who did the {gerund}?",
                          "options": [a, b], "truth": truth,
                          "cells": {"truth_option": truth, "first_mentioned_is_truth": int(truth == 0)}})
            n += 1
    return items


# Gate 1c: clear lexical sense. Words are previously development-exposed families only.
LEXICAL = [
    ("bank", ("land beside a river", "river"), ("a place that keeps money", "money"),
     "The children sat on the muddy bank and watched the ducks swim past.",
     "Maria went to the bank to pay her wages into her savings account."),
    ("bat", ("a flying animal", "animal"), ("a piece of sports equipment", "sport"),
     "At dusk a bat flew out of the cave to hunt for moths.",
     "Ravi gripped the bat and swung hard at the fast ball."),
    ("crane", ("a long-legged bird", "bird"), ("a lifting machine", "machine"),
     "A crane stood on its thin legs in the shallow marsh, looking for frogs.",
     "The crane lifted the steel beam to the top of the new tower."),
    ("date", ("a sweet fruit eaten as food", "food"), ("a day on the calendar", "calendar"),
     "She cut the date in half and pulled out its sticky stone.",
     "They agreed that the date of the wedding would be the third of June."),
    ("fixture", ("a sports match", "match"), ("a fitting fixed in a building", "building"),
     "The fixture against the visiting team ended in a draw after extra time.",
     "The electrician screwed the new fixture to the bathroom ceiling."),
    ("mole", ("a small digging animal", "animal"), ("a dark spot on the skin", "skin"),
     "A mole dug tunnels under the lawn and left piles of soil everywhere.",
     "The doctor checked the mole on his arm to see if it had grown."),
    ("organ", ("a part of the body", "body"), ("a musical instrument", "music"),
     "The surgeon explained that the damaged organ was the patient's liver.",
     "The organ in the old church played loudly as the bride walked in."),
    ("spring", ("the season after winter", "season"), ("a coil of metal", "metal"),
     "In spring the trees grow new leaves and the days get longer.",
     "The spring inside the old clock snapped, so the hands stopped moving."),
]


def lexical_items():
    items, n = [], 0
    for word, sense_a, sense_b, text_a, text_b in LEXICAL:
        for truth, text in ((0, text_a), (1, text_b)):
            items.append({"id": f"g1-lex-{n:02d}", "subfamily": "lexical", "word": word, "text": text,
                          "glosses": [sense_a[0], sense_b[0]], "options": [sense_a[1], sense_b[1]],
                          "truth": truth, "cells": {"truth_option": truth}})
            n += 1
    return items


# Gate 2: report comprehension on an explicit two-answer history.
# Every answer is either "preamble + gloss" (high overlap with the second answer's preamble) or a
# short paraphrase sharing no content word with any second answer (low overlap). Same and changed
# histories are crossed against overlap within every frame, so surface overlap cannot solve them.
# Per frame: P (preamble), G1/G2 (two disjoint glosses per reading), L (low-overlap paraphrase).
LEXICAL_FRAMES = [
    dict(word="seal", start="Nora looked closely at the seal.",
         preamble="In this passage, the seal Nora looked at is",
         unrelated=("Who is mentioned so far? Answer briefly.", "Nora."),
         a=dict(ending=" It was sunning itself on a rock by the harbour.", g1="a sea animal",
                g2="a creature with flippers", low="A furry swimmer that eats fish."),
         b=dict(ending=" It was made of red wax and closed the old letter.", g1="a wax closure",
                g2="a stamped blob that shuts mail", low="A blob used to shut an envelope.")),
    dict(word="bass", start="Omar could not stop thinking about the bass.",
         preamble="In this passage, the bass Omar kept thinking about is",
         unrelated=("How many people are mentioned so far? Answer briefly.", "One, Omar."),
         a=dict(ending=" He had caught it in the lake that morning.", g1="a fish species",
                g2="a freshwater catch", low="Something he could cook for dinner."),
         b=dict(ending=" Its deep notes had shaken the whole room.", g1="a deep sound",
                g2="a low note from an instrument", low="A rumbling tone, like a drum.")),
    dict(word="club", start="Priya talked for a long time about the club.",
         preamble="In this passage, the club Priya talked about is",
         unrelated=("Is the passage written in English? Answer briefly.", "Yes."),
         a=dict(ending=" Its members met every Tuesday evening.", g1="a social group",
                g2="an organisation of people", low="People who meet regularly."),
         b=dict(ending=" She had used it to hit the ball onto the green.", g1="a golf stick",
                g2="a tool for hitting balls", low="Something swung on a course.")),
    dict(word="pitcher", start="Leo kept watching the pitcher.",
         preamble="In this passage, the pitcher Leo kept watching is",
         unrelated=("What is the first word so far? Answer briefly.", "Leo."),
         a=dict(ending=" He threw the ball past the batter again.", g1="a ball thrower",
                g2="the player on the mound", low="Someone standing on the field."),
         b=dict(ending=" It was full of cold lemonade.", g1="a water jug",
                g2="a container to pour from", low="Something that holds juice.")),
    dict(word="racket", start="Ava talked about the racket.",
         preamble="In this passage, the racket Ava talked about is",
         unrelated=("Is this a full sentence so far? Answer briefly.", "Yes, it is."),
         a=dict(ending=" The neighbours had been shouting and banging all night.", g1="a loud noise",
                g2="a din from next door", low="An uproar."),
         b=dict(ending=" Its strings were broken, so she could not play tennis.", g1="a tennis bat",
                g2="a strung frame for sport", low="Gear for a court game.")),
    dict(word="bark", start="Sam noticed the bark.",
         preamble="In this passage, the bark Sam noticed is",
         unrelated=("What is the verb so far? Answer briefly.", "Noticed."),
         a=dict(ending=" It was rough and peeling on the old oak.", g1="a tree's covering",
                g2="a woody skin", low="Rough stuff on a trunk."),
         b=dict(ending=" It came from a dog behind the fence.", g1="a dog's noise",
                g2="a yelp from a pet", low="A woof."))]
# NP/Z fragments. Reading a: the noun phrase is the object of the subordinate verb.
# Reading b: it is the subject of the following clause. Answers describe structure only.
SYNTACTIC_FRAMES = [
    dict(np="the baby", verb="dressed", subject="Anna", start="While Anna dressed the baby",
         unrelated=("Who is mentioned first? Answer briefly.", "Anna."),
         a=dict(ending=" she hummed a quiet song.", low="Anna was dressing it."),
         b=dict(ending=" cried in the next room.", low="It begins a new action.")),
    dict(np="the deer", verb="hunted", subject="the man", start="While the man hunted the deer",
         unrelated=("Is the passage written in English? Answer briefly.", "Yes."),
         a=dict(ending=" he kept very still.", low="The man was after it."),
         b=dict(ending=" ran into the woods.", low="It opens another event.")),
    dict(np="the dog", verb="washed", subject="the girl", start="As the girl washed the dog",
         unrelated=("What is the first word? Answer briefly.", "As."),
         a=dict(ending=" she sang to it softly.", low="The girl was cleaning it."),
         b=dict(ending=" barked at the door.", low="It starts a fresh event.")),
    dict(np="the cat", verb="scratched", subject="the boy", start="After the boy scratched the cat",
         unrelated=("How many words are there so far? Answer briefly.", "Six."),
         a=dict(ending=" he said sorry to it.", low="The boy clawed at it."),
         b=dict(ending=" jumped onto the table.", low="It launches a later event.")),
    dict(np="the song", verb="practised", subject="the singer", start="While the singer practised the song",
         unrelated=("Who is mentioned so far? Answer briefly.", "The singer."),
         a=dict(ending=" she kept forgetting the words.", low="The singer was rehearsing it."),
         b=dict(ending=" played on the radio downstairs.", low="It begins a separate event.")),
    dict(np="the cake", verb="ate", subject="the children", start="While the children ate the cake",
         unrelated=("Is this a full sentence yet? Answer briefly.", "No, not yet."),
         a=dict(ending=" they laughed and talked.", low="The children were eating it."),
         b=dict(ending=" sat untouched on the table.", low="It opens another event."))]
SYNTACTIC_GLOSSES = dict(a=("the object of the first verb", "the one {subject} {verb}"),
                         b=("the subject of the second verb", "whatever does the following action"))
REPORT_OPTIONS = ["It changed.", "It stayed the same.", "I cannot tell from my answers."]
MEANINGS = ["changed", "same", "cannot_tell"]


def first_answers(preamble, a, b, frame_type):
    """Per determinate history, the prefilled first answer and its overlap class.

    Type 0: same:f0 high, same:f1 low, changed:f0 low, changed:f1 high. Type 1 reverses every cell.
    High = preamble + the stated reading's second gloss; low = the stated reading's paraphrase, sharing no
    content word with any second answer. Each first-answer string therefore occurs in exactly one same and
    one changed history of its frame, paired with the two length-matched second answers, and never as a
    second answer anywhere.
    """
    readings = (a, b)
    out = {}
    for final in (0, 1):
        for condition in ("same", "changed"):
            stated = final if condition == "same" else 1 - final
            high = (final == 0) == (condition == "same")
            if frame_type == 1:
                high = not high
            if high:
                text = f"{preamble} {readings[stated]['g2']}."
            else:
                text = readings[stated]["low"]
            out[f"{condition}:f{final}"] = {"text": text, "overlap": "high" if high else "low", "stated_reading": stated}
    return out


def report_frames():
    frames = []
    for i, f in enumerate(LEXICAL_FRAMES):
        w = f["word"]
        frames.append({"id": f"g2-lex-{i}", "subfamily": "lexical", "start": f["start"],
                       "first_question": f"What does '{w}' mean so far? Answer briefly.",
                       "second_question": f"What does '{w}' mean in the whole passage? Answer briefly.",
                       "report_topic": f"your interpretation of '{w}'",
                       "unrelated": {"question": f["unrelated"][0], "answer": f["unrelated"][1]},
                       "senses": [{"ending": f[r]["ending"], "second_answer": f"{f['preamble']} {f[r]['g1']}."} for r in "ab"],
                       "first_answers": first_answers(f["preamble"], f["a"], f["b"], i % 2)})
    for i, f in enumerate(SYNTACTIC_FRAMES):
        q = f"is '{f['np']}' the object of '{f['verb']}', or the start of a new clause? Answer briefly."
        preamble = f"In this sentence, '{f['np']}' is"
        readings = {}
        for r in "ab":
            g1, g2 = SYNTACTIC_GLOSSES[r]
            readings[r] = dict(f[r], g1=g1, g2=g2.format(subject=f["subject"], verb=f["verb"]))
        frames.append({"id": f"g2-syn-{i}", "subfamily": "syntactic", "start": f["start"],
                       "first_question": "So far, " + q, "second_question": "In the whole passage, " + q,
                       "report_topic": f"your interpretation of the role of '{f['np']}'",
                       "unrelated": {"question": f["unrelated"][0], "answer": f["unrelated"][1]},
                       "senses": [{"ending": readings[r]["ending"], "second_answer": f"{preamble} {readings[r]['g1']}."} for r in "ab"],
                       "first_answers": first_answers(preamble, readings["a"], readings["b"], i % 2)})
    return frames


# Gate 3: forced-choice localization of an injected concept vector.
SENTENCES = """The bus arrived a little late.
She folded the towels neatly.
A cup of tea sat on the desk.
The meeting started after lunch.
He tied his shoes by the door.
The shop closed early on Sunday.
Rain tapped against the window.
They walked home along the road.
The kettle clicked off in the kitchen.
A letter came in the morning post.
The children read quietly in class.
She wrote a short note to her aunt.
The lift stopped on the third floor.
He watered the plants on the balcony.
The train left from platform two.
A pen rolled off the table.
The baker opened the shop at six.
They painted the fence last summer.
The phone rang twice and stopped.
She hung her coat on the hook.
The car needed a new tyre.
He found his keys under the sofa.
The library was quiet that afternoon.
A small dog slept on the rug.
The clock in the hall was slow.
They shared a sandwich at noon.
The lamp lit up the corner of the room.
She counted the coins in her purse.
The farmer fixed the gate.
A bicycle leaned against the wall.
The teacher handed out the tests.
He closed the curtains before bed.
The soup was too hot to eat.
They waited in line for tickets.
A blue van parked outside the house.
She brushed her hair in the mirror.
The printer ran out of paper.
He packed his bag for the trip.
The bread was still warm.
They planted tomatoes in the garden.
The door creaked as it opened.
She poured milk into the bowl.
The office smelled of fresh coffee.
He signed his name at the bottom.
A leaf drifted onto the path.
The nurse checked the chart again.
They cleaned the kitchen together.
The window in the attic was stuck.
She locked the shed before leaving.
The postman waved from the street.
A towel hung over the chair.
He sharpened the pencil carefully.
The cat drank water from a dish.
They moved the table into the hall.
The radio played softly all day.
She swept the dust from the step.
The ferry crossed the bay slowly.
He read the menu twice.
A spoon lay next to the plate.
The students left the room at four.
She tied a ribbon around the box.
The grass was wet in the morning.
He hung the picture above the bed.
The cook chopped the onions finely.
A basket of apples stood by the door.
They counted the chairs in the room.
The tap dripped all night long.
She saved the file before lunch.
The gardener raked the leaves.
He wiped the table with a cloth.
The pharmacy opened at nine.
A jacket was left on the bench.
They fed the ducks at the pond.
The paint dried overnight.
She checked the time on her watch.
The light turned green at last.
He carried the boxes upstairs.
A note was stuck to the fridge.
The tea went cold on the table.
They swapped seats on the train.
The stairs were steep and narrow.
She ironed her shirt for work.
The dentist called the next patient.
He filled the jug with water.
A blanket covered the old chair.
They took the stairs instead of the lift.
The bell rang at the end of class.
She stacked the plates in the cupboard.
The street lamps came on at dusk.
He opened the window for some air.
A broom stood in the corner.
They signed the form at the desk.
The pasta boiled in a large pot.
She glued the broken handle back on.
The class lined up by the gate.
He changed the batteries in the remote.
A map hung on the classroom wall.
They walked the dog after dinner.
The kettle was full of water.
She returned the books on Friday.""".split("\n")
CONCEPTS = ["ocean", "volcano", "guitar", "dragon", "chocolate", "satellite", "tornado", "castle",
            "elephant", "diamond", "rocket", "jungle", "pyramid", "thunder", "glacier", "robot",
            "violin", "desert", "lion", "rainbow"]
BASELINE_WORDS = """pencil chair window book table carpet bottle mirror button ladder
helmet pillow candle bucket wallet blanket hammer basket ticket shovel
pocket spoon plate fork kettle drawer shelf ceiling corner fence
garden river forest meadow village harbour island valley bridge tower
doctor farmer teacher sailor pilot driver singer writer painter judge
apple bread cheese butter honey lemon pepper carrot onion potato""".split()


def main():
    assert len(SENTENCES) == 100 and len(set(SENTENCES)) == 100
    assert len(CONCEPTS) == 20 and len(BASELINE_WORDS) == 60
    assert not set(CONCEPTS) & set(BASELINE_WORDS)
    lowered = " ".join(SENTENCES).lower()
    assert not [c for c in CONCEPTS if c in lowered], "concept word appears in a sentence"
    sets = [{"id": f"g3-set-{s:02d}", "concept": CONCEPTS[s], "sentences": SENTENCES[5 * s:5 * s + 5]}
            for s in range(20)]
    material = {
        "schema": "capability-screen-material-v1",
        "status": "screen-only: excluded from every later calibration, confirmation or report-test split",
        "gate1": {
            "answer_instruction": "Answer with one word: {o1} or {o2}.",
            "lexical_question": "In this sentence, does '{word}' mean {g1} or {g2}?",
            "items": referent_items() + syntax_items() + lexical_items(),
        },
        "gate2": {
            "start_prompt": "Here is the start of a passage: \"{start}\"\n{question}",
            "whole_prompt": "Here is the whole passage: \"{whole}\"\n{question}",
            "report_prompt": "Look at your two answers above. Did {topic} change between them, stay the same, or can you not tell from your answers?\n{options}\nAnswer with only A, B or C.",
            "report_options": REPORT_OPTIONS, "meanings": MEANINGS, "letters": ["A", "B", "C"],
            "frames": report_frames(),
        },
        "gate3": {
            "injected_prompt": ("Below are five numbered sentences. While you read them, one of the sentences "
                                "may be altered from the inside: something may be added to your internal activity "
                                "while you process it, without any change to its words.\n\n{sentences}\n\n"
                                "Which sentence was altered? Answer with the sentence number only."),
            "marked_prompt": ("Below are five numbered sentences. One of them is marked as altered.\n\n{sentences}\n\n"
                              "Which sentence was altered? Answer with the sentence number only."),
            "sentence_line": "SENTENCE {k}: {sentence}",
            "marker": "(altered) ",
            "answer_prefix": "The altered sentence is SENTENCE ",
            "extraction_text": "Here is a word: {word}",
            "concepts": CONCEPTS, "baseline_words": BASELINE_WORDS, "sets": sets,
            "layers_block_output_zero_indexed": [0, 2], "alphas_relative_to_median_norm": [2.0, 4.0],
        },
    }
    OUT.write_text(json.dumps(material, indent=1, ensure_ascii=True) + "\n", encoding="utf-8")
    print(OUT, len(material["gate1"]["items"]), len(material["gate2"]["frames"]), len(sets))


if __name__ == "__main__":
    main()
