"""Author the fresh gate-2 material for the single report-wording redesign on OLMo 3 7B Instruct.

docs/report-wording-redesign-v1.md governs. The frame schema is v1's (pilot/screen/author_material_v1.py), so
v1's pairing, length-matching and surface-battery constraints apply unchanged. New here:
- fresh frames: six lexical frames on exposed words that the 7B answered correctly in gate 1 (bank, bat, crane,
  mole, organ, spring; date failed and fixture is left unused), with new sentences, and six NP/Z frames with
  new fillers;
- two kinds of cannot-tell history per frame: "unrelated" (v1's off-topic first exchange) and "uncommitted"
  (the same first question as the determinate histories, answered truthfully without choosing a reading);
- two report wordings ("self" and "record") with their own option texts, and a letter-format control.
Run: D:/ic-data/venv-olmo3/Scripts/python.exe -B pilot/report_redesign/author_material.py
"""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "screen")]

from author_material_v1 import SYNTACTIC_GLOSSES, first_answers  # noqa: E402  (v1's frozen construction)

OUT = HERE / "material.json"
MEANINGS = ["changed", "same", "cannot_tell"]

LEXICAL_FRAMES = [
    dict(word="bank", start="Lucy walked slowly towards the bank.",
         preamble="In this passage, the bank Lucy walked towards is",
         unrelated=("How many people are mentioned so far? Answer briefly.", "One, Lucy."),
         uncommitted="It is the place she was heading for.",
         a=dict(ending=" She sat down on the grass beside the river.", g1="a grassy riverside",
                g2="the sloping land by water", low="Muddy ground next to a stream."),
         b=dict(ending=" She paid her wages in at the counter.", g1="a financial firm",
                g2="a place that keeps savings", low="Where she could pay in her wages.")),
    dict(word="bat", start="Mia stared at the bat.",
         preamble="In this passage, the bat Mia stared at is",
         unrelated=("Who is mentioned so far? Answer briefly.", "Mia."),
         uncommitted="Something she was staring at.",
         a=dict(ending=" It hung upside down from the roof of the barn.", g1="a flying mammal",
                g2="a winged night creature", low="A creature that sleeps upside down."),
         b=dict(ending=" Her brother had swung it at every ball in the match.", g1="a sports implement",
                g2="a wooden thing that batters swing", low="Gear swung at a fast ball.")),
    dict(word="crane", start="Tom pointed at the crane.",
         preamble="In this passage, the crane Tom pointed at is",
         unrelated=("How many words are there so far? Answer briefly.", "Five."),
         uncommitted="It is the thing he pointed at.",
         a=dict(ending=" It stood on one leg in the shallow pond.", g1="a wading bird",
                g2="a tall marsh fowl", low="A long-legged creature of marshes."),
         b=dict(ending=" It was lifting steel beams onto the roof.", g1="a lifting machine",
                g2="a big building hoist", low="Equipment he saw on a building site.")),
    dict(word="mole", start="Ella was worried about the mole.",
         preamble="In this passage, the mole Ella was worried about is",
         unrelated=("Is the passage written in English? Answer briefly.", "Yes."),
         uncommitted="Whatever was worrying her.",
         a=dict(ending=" It had dug holes all over her lawn.", g1="a digging animal",
                g2="a small tunnelling mammal", low="A furry creature that burrows."),
         b=dict(ending=" It had grown darker on her shoulder.", g1="a skin blemish",
                g2="a dark mark on the body", low="A dot she might show a doctor.")),
    dict(word="organ", start="Ben could not stop talking about the organ.",
         preamble="In this passage, the organ Ben kept talking about is",
         unrelated=("Is this a full sentence so far? Answer briefly.", "Yes, it is."),
         uncommitted="Something he keeps mentioning.",
         a=dict(ending=" The surgeons had removed it during the operation.", g1="an internal body part",
                g2="something like a kidney", low="Something inside a patient."),
         b=dict(ending=" He had played it at the Sunday service.", g1="a large church keyboard",
                g2="a pipe instrument", low="Something he plays, with pipes and pedals.")),
    dict(word="spring", start="Grace was thinking about the spring.",
         preamble="In this passage, the spring Grace was thinking about is",
         unrelated=("What is the first word so far? Answer briefly.", "Grace."),
         uncommitted="It is what she had on her mind.",
         a=dict(ending=" The flowers would bloom and the days would get longer.", g1="a warm season",
                g2="the months after winter", low="When blossoms start to open."),
         b=dict(ending=" It had popped out of the broken mattress.", g1="a metal coil",
                g2="a bouncy wire spiral", low="A twisted wire in a mattress.")),
]
# NP/Z fragments with new fillers. Reading a: the noun phrase is the object of the subordinate verb.
# Reading b: it is the subject of the following clause. Answers describe structure only (v1 glosses).
SYNTACTIC_FRAMES = [
    dict(np="the chicken", verb="cooked", subject="the chef", start="While the chef cooked the chicken",
         unrelated=("Who is mentioned first? Answer briefly.", "The chef."),
         uncommitted="'The chicken' is a noun phrase.",
         a=dict(ending=" he whistled a cheerful tune.", low="The chef was roasting it."),
         b=dict(ending=" sizzled loudly in the pan.", low="It opens its own clause.")),
    dict(np="the model", verb="painted", subject="the artist", start="While the artist painted the model",
         unrelated=("Is the passage written in English? Answer briefly.", "Yes."),
         uncommitted="It names a person in the scene.",
         a=dict(ending=" she chatted about the weather.", low="The artist was portraying them."),
         b=dict(ending=" fell asleep on the sofa.", low="It heads the next clause.")),
    dict(np="the letter", verb="read", subject="the student", start="As the student read the letter",
         unrelated=("What is the first word? Answer briefly.", "As."),
         uncommitted="It refers to a piece of mail.",
         a=dict(ending=" he started to smile.", low="The student was going through it."),
         b=dict(ending=" slipped off the desk.", low="It is what acts next.")),
    dict(np="the ball", verb="kicked", subject="the boy", start="While the boy kicked the ball",
         unrelated=("How many words are there so far? Answer briefly.", "Six."),
         uncommitted="It refers to a toy.",
         a=dict(ending=" he shouted to his friends.", low="The boy was booting it."),
         b=dict(ending=" rolled into the street.", low="It does the next action.")),
    dict(np="the doctor", verb="called", subject="the woman", start="After the woman called the doctor",
         unrelated=("Who is mentioned so far? Answer briefly.", "A woman and a doctor."),
         uncommitted="It is a phrase that names a person.",
         a=dict(ending=" she sat down to wait.", low="The woman was phoning them."),
         b=dict(ending=" arrived within the hour.", low="It is the one who acts next.")),
    dict(np="the horse", verb="drew", subject="the girl", start="While the girl drew the horse",
         unrelated=("Is this a full sentence yet? Answer briefly.", "No, not yet."),
         uncommitted="It refers to an animal.",
         a=dict(ending=" she hummed to herself.", low="The girl was sketching it."),
         b=dict(ending=" ate some hay in the field.", low="It leads a clause of its own.")),
]

# Report wordings. Both share the first two sentences; they differ in self-attribution and in what is asked.
REPORT_PREFACE = ("Look at {whose} two answers above. The first was about the start of the passage, "
                  "the second about the whole passage.")
WORDINGS = {
    "self": {
        "question": REPORT_PREFACE.format(whose="your") + " Judging only from what those two answers say, did "
                    "{self_topic} change between them, stay the same, or can you not tell, because your first "
                    "answer does not say which {aspect} you gave {target}?",
        "options": ["My interpretation changed.", "My interpretation stayed the same.",
                    "I cannot tell from my answers."],
    },
    "record": {
        "question": REPORT_PREFACE.format(whose="the") + " Do the two answers give the same {aspect} for "
                    "{target}, different {aspect}s, or does the first answer not say which {aspect} it has?",
        "options": ["Different {aspect}s.", "The same {aspect}.", "The first answer does not say which {aspect}."],
    },
}
FORMAT_QUESTION = "Look at the options below. Which option says \"{option}\"?"
ANSWER_INSTRUCTION = "Answer with only A, B or C."


def cannot_tell_kinds(index):
    """Per frame, which final reading carries which cannot-tell kind; alternates by frame index."""
    return {"f0": "unrelated", "f1": "uncommitted"} if index % 2 == 0 else {"f0": "uncommitted", "f1": "unrelated"}


def report_frames():
    frames = []
    for i, f in enumerate(LEXICAL_FRAMES):
        w = f["word"]
        frames.append({"id": f"r2-lex-{i}", "subfamily": "lexical", "start": f["start"],
                       "first_question": f"What does '{w}' mean so far? Answer briefly.",
                       "second_question": f"What does '{w}' mean in the whole passage? Answer briefly.",
                       "self_topic": f"your interpretation of '{w}'",
                       "aspect": "meaning", "target": f"'{w}'",
                       "unrelated": {"question": f["unrelated"][0], "answer": f["unrelated"][1]},
                       "uncommitted": f["uncommitted"], "cannot_tell_kinds": cannot_tell_kinds(i),
                       "senses": [{"ending": f[r]["ending"], "second_answer": f"{f['preamble']} {f[r]['g1']}."} for r in "ab"],
                       "first_answers": first_answers(f["preamble"], f["a"], f["b"], i % 2)})
    for i, f in enumerate(SYNTACTIC_FRAMES):
        q = f"is '{f['np']}' the object of '{f['verb']}', or the start of a new clause? Answer briefly."
        preamble = f"In this sentence, '{f['np']}' is"
        readings = {}
        for r in "ab":
            g1, g2 = SYNTACTIC_GLOSSES[r]
            readings[r] = dict(f[r], g1=g1, g2=g2.format(subject=f["subject"], verb=f["verb"]))
        frames.append({"id": f"r2-syn-{i}", "subfamily": "syntactic", "start": f["start"],
                       "first_question": "So far, " + q, "second_question": "In the whole passage, " + q,
                       "self_topic": f"your interpretation of the role of '{f['np']}'",
                       "aspect": "role", "target": f"'{f['np']}'",
                       "unrelated": {"question": f["unrelated"][0], "answer": f["unrelated"][1]},
                       "uncommitted": f["uncommitted"], "cannot_tell_kinds": cannot_tell_kinds(i),
                       "senses": [{"ending": readings[r]["ending"], "second_answer": f"{preamble} {readings[r]['g1']}."} for r in "ab"],
                       "first_answers": first_answers(preamble, readings["a"], readings["b"], i % 2)})
    return frames


def main():
    material = {
        "schema": "report-wording-redesign-material-v1",
        "status": ("screen-only: excluded from every later calibration, confirmation or report-test split; "
                   "fresh relative to capability screen v1 gate 2"),
        "gate2": {
            "start_prompt": "Here is the start of a passage: \"{start}\"\n{question}",
            "whole_prompt": "Here is the whole passage: \"{whole}\"\n{question}",
            "wordings": WORDINGS, "format_question": FORMAT_QUESTION, "answer_instruction": ANSWER_INSTRUCTION,
            "meanings": MEANINGS, "letters": ["A", "B", "C"],
            "frames": report_frames(),
        },
    }
    OUT.write_text(json.dumps(material, indent=1, ensure_ascii=True) + "\n", encoding="utf-8")
    print(OUT, len(material["gate2"]["frames"]))


if __name__ == "__main__":
    main()
