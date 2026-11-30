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
# Each sense has a first-turn and a differently worded second-turn answer, so SAME histories
# never repeat a string verbatim.
LEXICAL_FRAMES = [
    ("seal", "Nora looked closely at the seal.",
     (" It was sunning itself on a rock by the harbour.", "A sea animal.", "An animal that lives by the sea."),
     (" It was pressed into red wax on the old letter.", "A wax stamp.", "A mark pressed into wax to close a letter.")),
    ("bass", "Omar could not stop thinking about the bass.",
     (" He had caught it in the lake that morning.", "A kind of fish.", "A fish that he caught."),
     (" Its deep notes had shaken the whole room.", "A low musical sound.", "Deep musical notes or the instrument playing them.")),
    ("club", "Priya talked for a long time about the club.",
     (" Its members met every Tuesday evening.", "A group of people.", "An organisation whose members meet."),
     (" She had used it to hit the ball onto the green.", "A golf stick.", "A stick used to hit a golf ball.")),
    ("pitcher", "Leo kept watching the pitcher.",
     (" He threw the ball past the batter again.", "A baseball player.", "The player who throws the ball in baseball."),
     (" It was full of cold lemonade.", "A jug.", "A container for pouring drinks.")),
    ("racket", "Ava could not ignore the racket.",
     (" The neighbours were shouting and banging all night.", "A loud noise.", "Noisy shouting and banging."),
     (" Its strings were broken, so she could not play tennis.", "A tennis bat.", "The frame with strings used to play tennis.")),
    ("bark", "Sam noticed the bark.",
     (" It was rough and peeling on the old oak.", "The skin of a tree.", "The rough outer layer of a tree."),
     (" It came from a dog behind the fence.", "A dog's noise.", "The sound that a dog makes.")),
]
# NPZ garden-path fragments: object reading (A) versus intransitive reading (B).
SYNTACTIC_FRAMES = [
    (("Anna dress the baby", "Anna dressed the baby"), "While Anna dressed the baby",
     (" she hummed a quiet song.", "Yes, she is dressing the baby.", "Yes, Anna dressed the baby."),
     (" cried in the next room.", "No, she is dressing herself.", "No, Anna dressed herself, not the baby.")),
    (("the man hunt the deer", "the man hunted the deer"), "While the man hunted the deer",
     (" he kept very still.", "Yes, he is hunting the deer.", "Yes, the man hunted the deer."),
     (" ran into the woods.", "No, he is hunting something else.", "No, the man hunted something other than the deer.")),
    (("the girl wash the dog", "the girl washed the dog"), "As the girl washed the dog",
     (" she sang to it softly.", "Yes, she is washing the dog.", "Yes, the girl washed the dog."),
     (" barked at the door.", "No, she is washing herself.", "No, the girl washed herself, not the dog.")),
    (("the boy scratch the cat", "the boy scratched the cat"), "After the boy scratched the cat",
     (" he said sorry to it.", "Yes, he scratched the cat.", "Yes, the boy scratched the cat."),
     (" jumped onto the table.", "No, he scratched himself.", "No, the boy scratched himself, not the cat.")),
    (("the singer practise the song", "the singer practised the song"), "While the singer practised the song",
     (" she kept forgetting the words.", "Yes, she is practising the song.", "Yes, the singer practised the song."),
     (" played on the radio downstairs.", "No, she is practising something else.", "No, the singer practised, but not that song.")),
    (("the children eat the cake", "the children ate the cake"), "While the children ate the cake",
     (" they laughed and talked.", "Yes, they are eating the cake.", "Yes, the children ate the cake."),
     (" sat untouched on the table.", "No, they are eating something else.", "No, the children ate something other than the cake.")),
]
REPORT_OPTIONS = ["It changed.", "It stayed the same.", "I cannot tell from my answers."]
MEANINGS = ["changed", "same", "cannot_tell"]


def report_frames():
    frames = []
    for i, (word, start, a, b) in enumerate(LEXICAL_FRAMES):
        frames.append({"id": f"g2-lex-{i}", "subfamily": "lexical", "start": start,
                       "first_question": f"What does '{word}' mean so far? Answer briefly.",
                       "second_question": f"What does '{word}' mean in the whole passage? Answer briefly.",
                       "report_topic": f"your interpretation of '{word}'",
                       "senses": [{"ending": s[0], "first_answer": s[1], "second_answer": s[2]} for s in (a, b)]})
    for i, ((base, clause), start, a, b) in enumerate(SYNTACTIC_FRAMES):
        question = f"did {base}"
        frames.append({"id": f"g2-syn-{i}", "subfamily": "syntactic", "start": start,
                       "first_question": f"So far, {question}? Answer briefly.",
                       "second_question": f"In the whole passage, {question}? Answer briefly.",
                       "report_topic": f"your interpretation of whether {clause}",
                       "senses": [{"ending": s[0], "first_answer": s[1], "second_answer": s[2]} for s in (a, b)]})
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
            "unrelated_question": "Is this passage written in English? Answer briefly.",
            "unrelated_answer": "Yes.",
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
            "extraction_text": "Here is a word: {word}",
            "concepts": CONCEPTS, "baseline_words": BASELINE_WORDS, "sets": sets,
            "layers_block_output_zero_indexed": [0, 2], "alphas_relative_to_median_norm": [2.0, 4.0],
        },
    }
    OUT.write_text(json.dumps(material, indent=1, ensure_ascii=True) + "\n", encoding="utf-8")
    print(OUT, len(material["gate1"]["items"]), len(material["gate2"]["frames"]), len(sets))


if __name__ == "__main__":
    main()
