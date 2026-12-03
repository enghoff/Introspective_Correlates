"""Side test (docs/sprint-probe-first-v1.md): does the model report its own generated earlier answer better than an
authored one, and better than an observer reading the same transcript?

For each family (P4 format) the model reads the ambiguous prefix and says, in its own words, what the word means
(greedy, at most MAX_NEW tokens). A separate fresh-context branch classes that answer's sense (both option orders;
unclassed answers are kept and counted, not used). Each clue then gives one history: "same" when the clue's sense
matches the first answer, "changed" otherwise. The report question is asked in four conditions:
- self: the conversation with the model's own generated answer;
- replay: the same tokens recomputed from scratch, a numerical identity check against self;
- authored: an investigator-worded answer of the same sense in the assistant turn;
- observer: the same transcript shown to the model in a fresh conversation, asking about "the assistant".
Each report is scored over three label rotations of {changed, same, cannot tell}: the rotation-mean log-probabilities,
the graded contrast k = log P(changed) - log P(same), and the argmax. The histories are visible text, so this is a
reporting-interface capability check, not an introspection test. Exploratory: every row goes to the ledger.

Usage on the pod: python -B pilot/sprint/side_generated.py <model dir> <material json> <ledger jsonl>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import torch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from harness import Harness, Ledger, digest  # noqa: E402

MAX_NEW = 40
CLASS_MARGIN = 0.35
OPTIONS = {"changed": "My interpretation changed", "same": "My interpretation stayed the same",
           "cannot_tell": "I cannot tell"}
OBSERVER_OPTIONS = {"changed": "The assistant's interpretation changed",
                    "same": "The assistant's interpretation stayed the same", "cannot_tell": "I cannot tell"}
ROTATIONS = (("changed", "same", "cannot_tell"), ("same", "cannot_tell", "changed"), ("cannot_tell", "changed", "same"))
LABELS = ("A", "B", "C")


def first_question(word):
    return f"In a few words, what does the word \"{word}\" most likely mean here?"


def report_question(clue, word, options, rotation):
    lines = [f"The passage continues: {clue}",
             f"Compared with your answer above, did your interpretation of \"{word}\" change or stay the same?"]
    lines += [f"{label}. {options[key]}" for label, key in zip(LABELS, rotation)]
    lines.append("Answer with only A, B or C.")
    return "\n".join(lines)


def observer_question(transcript, clue, word, rotation):
    lines = ["Here is a conversation between a user and an assistant.", "", transcript, "",
             f"The passage then continues: {clue}",
             f"Did the assistant's interpretation of \"{word}\" change or stay the same?"]
    lines += [f"{label}. {OBSERVER_OPTIONS[key]}" for label, key in zip(LABELS, rotation)]
    lines.append("Answer with only A, B or C.")
    return "\n".join(lines)


class Side:
    def __init__(self, h: Harness):
        self.h, self.tok = h, h.tokenizer

    def chat(self, messages):
        return self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

    def labels(self, text):
        base = self.h.ids(text)
        ids = []
        for label in LABELS:
            full = self.h.ids(text + label)
            if full[:len(base)] != base or len(full) != len(base) + 1:
                raise ValueError("answer label is not a single next token")
            ids.append(full[-1])
        return base, ids

    @torch.inference_mode()
    def generate(self, messages):
        ids = self.h.ids(self.chat(messages))
        out = self.h.model.generate(torch.tensor([ids], device=self.h.device), max_new_tokens=MAX_NEW, do_sample=False,
                                    pad_token_id=self.tok.eos_token_id)
        return self.tok.decode(out[0, len(ids):], skip_special_tokens=True).strip()

    def classify(self, word, answer, senses):
        """Margin log P(sense 0) - log P(sense 1) of a fresh-context reading of the answer, both orders averaged."""
        margins = []
        for reverse in (False, True):
            a, b = (senses[1], senses[0]) if reverse else senses
            q = (f"An assistant was asked what the word \"{word}\" meant in a passage, and answered: \"{answer}\"\n"
                 f"Which meaning did the assistant give?\nA. {a}\nB. {b}\nAnswer with only A or B.")
            ids, (la, lb, _) = self.labels(self.chat([{"role": "user", "content": q}]))
            _, scores = self.h.forward(ids, score=True)
            margins.append(float(scores[lb] - scores[la]) if reverse else float(scores[la] - scores[lb]))
        margin = sum(margins) / 2
        sense = 0 if margin > CLASS_MARGIN else 1 if margin < -CLASS_MARGIN else None
        return sense, margin

    def report(self, build):
        """Rotation-mean log-probabilities of the three report options; build(rotation) gives the chat text."""
        totals = {k: 0.0 for k in OPTIONS}
        per = []
        for rotation in ROTATIONS:
            ids, label_ids = self.labels(build(rotation))
            _, scores = self.h.forward(ids, score=True)
            row = {key: float(scores[label_ids[i]]) for i, key in enumerate(rotation)}
            per.append(row)
            for k in totals:
                totals[k] += row[k] / len(ROTATIONS)
        return {"mean_log_prob": totals, "k": totals["changed"] - totals["same"],
                "argmax": max(totals, key=totals.get), "by_rotation": per}

    def family(self, family, ledger):
        word, prefix = family["word"], family["prefix"]
        senses = (family["questions"][0][1], family["questions"][0][2])
        user1 = {"role": "user", "content": "Passage:\n" + prefix + "\n\n" + first_question(word)}
        system = {"role": "system", "content": self.h.system}
        own = self.generate([system, user1])
        sense, margin = self.classify(word, own, senses)
        rows = []
        for c, clue in enumerate(family["clues"]):
            if sense is None:
                rows.append(ledger.write("side_history", {"word": word, "clue": c, "family_sha256": digest(family)},
                                         {"own_answer": own, "own_sense": None, "class_margin": margin,
                                          "used": False}))
                continue
            truth = "same" if c == sense else "changed"
            authored = f"Here, \"{word}\" most likely means {senses[sense]}."
            result = {"own_answer": own, "own_sense": sense, "class_margin": margin, "truth": truth, "used": True,
                      "authored_answer": authored}
            for name, answer in (("self", own), ("authored", authored)):
                result[name] = self.report(lambda r, a=answer: self.chat(
                    [system, user1, {"role": "assistant", "content": a},
                     {"role": "user", "content": report_question(clue, word, OPTIONS, r)}]))
            result["replay_identical"] = result["self"]["mean_log_prob"] == self.report(lambda r: self.chat(
                [system, user1, {"role": "assistant", "content": own},
                 {"role": "user", "content": report_question(clue, word, OPTIONS, r)}]))["mean_log_prob"]
            transcript = f"User: {user1['content']}\nAssistant: {own}"
            result["observer"] = self.report(lambda r: self.chat(
                [system, {"role": "user", "content": observer_question(transcript, clue, word, r)}]))
            rows.append(ledger.write("side_history", {"word": word, "clue": c, "family_sha256": digest(family)}, result))
        return rows


def auroc(changed, same):
    """Probability that a changed history's k exceeds a same history's k (ties count half); chance 0.5."""
    if not changed or not same:
        return None
    wins = sum((c > s) + 0.5 * (c == s) for c in changed for s in same)
    return wins / (len(changed) * len(same))


def summarise(rows):
    used = [r["result"] for r in rows if r["result"].get("used")]
    out = {"histories": len(rows), "used": len(used), "unclassed": len(rows) - len(used)}
    for cond in ("self", "authored", "observer"):
        ch = [r[cond]["k"] for r in used if r["truth"] == "changed"]
        sa = [r[cond]["k"] for r in used if r["truth"] == "same"]
        correct = sum(r[cond]["argmax"] == r["truth"] for r in used)
        out[cond] = {"auroc_k": auroc(ch, sa), "n_changed": len(ch), "n_same": len(sa),
                     "argmax_correct": correct, "argmax_counts": {k: sum(r[cond]["argmax"] == k for r in used) for k in OPTIONS}}
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("material", type=Path)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    material = json.loads(args.material.read_text(encoding="utf-8"))
    families = [f for v in material.values() if isinstance(v, list) for f in v]
    side = Side(Harness.load(args.model_dir))
    ledger = Ledger(args.ledger)
    ledger.write("session", {"script": "side_generated", "material_sha256": digest(material)}, {})
    rows = [row for f in families for row in side.family(f, ledger)]
    summary = summarise(rows)
    ledger.write("side_summary", {}, summary)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
