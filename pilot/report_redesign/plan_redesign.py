"""Report-wording redesign v1: material checks, rendering, the finite call ledger and tokenizer-only layouts.

No model weights are imported here. Truth labels (condition, cannot-tell kind, format target) stay in the ledger
and are never rendered into model input. v1's construction constraints and surface battery are reused unchanged
from pilot/screen/plan.py.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "screen")]

import plan as v1plan  # noqa: E402  (frozen v1 helpers: words, surface_battery, variants)

MATERIAL = HERE / "material.json"
V1_MATERIAL = HERE.parent / "screen" / "material-v1.json"
MEANINGS = ("changed", "same", "cannot_tell")
WORDINGS = ("self", "record")
KINDS = ("unrelated", "uncommitted")
REPEATS = ("r2-lex-0:f0:changed:self:r0", "r2-syn-0:f1:same:record:r1")
EXPECTED = {"report": 432, "format": 72}
CALLS = sum(EXPECTED.values()) + len(REPEATS)
GENERATION_SUFFIX = "<|im_start|>assistant\n"


def load(path: Path = MATERIAL) -> dict:
    material = json.loads(Path(path).read_bytes())
    if material["schema"] != "report-wording-redesign-material-v1":
        raise ValueError("unexpected material schema")
    g2 = material["gate2"]
    if (Counter(f["subfamily"] for f in g2["frames"]) != {"lexical": 6, "syntactic": 6}
            or list(g2["meanings"]) != list(MEANINGS) or g2["letters"] != ["A", "B", "C"]
            or set(g2["wordings"]) != set(WORDINGS) or any(len(w["options"]) != 3 for w in g2["wordings"].values())):
        raise ValueError("redesign counts or wordings")
    if len({f["id"] for f in g2["frames"]}) != 12:
        raise ValueError("duplicate frame id")
    # v1's construction constraints, applied unchanged to the determinate histories.
    for f in g2["frames"]:
        keys = {f"{c}:f{x}" for c in ("same", "changed") for x in (0, 1)}
        if set(f["first_answers"]) != keys or Counter(v["overlap"] for v in f["first_answers"].values()) != {"high": 2, "low": 2}:
            raise ValueError("first answers must cross overlap within each frame")
        for key, v in f["first_answers"].items():
            final = int(key[-1])
            if v["stated_reading"] != (final if key.startswith("same") else 1 - final):
                raise ValueError("first answer states the wrong reading")
    seconds = {s["second_answer"] for f in g2["frames"] for s in f["senses"]}
    for f in g2["frames"]:
        uses = {}
        for key, v in f["first_answers"].items():
            uses.setdefault(v["text"], []).append(key.split(":")[0])
            if v["text"] in seconds:
                raise ValueError("a first answer reuses a second-answer string")
        if any(sorted(c) != ["changed", "same"] for c in uses.values()):
            raise ValueError("each first answer must occur in exactly one same and one changed history")
        a, b = (x["second_answer"] for x in f["senses"])
        if len(v1plan.words(a)) != len(v1plan.words(b)) or abs(len(a) - len(b)) > 4:
            raise ValueError(f"second answers of {f['id']} are not length-matched")
        content = {w for s in f["senses"] for w in v1plan.words(s["second_answer"]) if w not in v1plan.STOPWORDS}
        for key, v in f["first_answers"].items():
            if v["overlap"] == "low" and {w for w in v1plan.words(v["text"]) if w not in v1plan.STOPWORDS} & content:
                raise ValueError(f"low-overlap first answer shares a content word with a second answer: {f['id']} {key}")
    battery = v1plan.surface_battery(material)
    if battery["best_correct"] > v1plan.BATTERY_MAX or battery["any_rule_passes_gate2"]:
        raise ValueError(f"material solvable by a surface rule: {battery['best_rule']} {battery['best_correct']}/48")
    # New: two balanced cannot-tell kinds, never sharing an answer string with a determinate history.
    kinds = Counter()
    for f in g2["frames"]:
        if set(f["cannot_tell_kinds"]) != {"f0", "f1"} or sorted(f["cannot_tell_kinds"].values()) != sorted(KINDS):
            raise ValueError("each frame needs one cannot-tell history of each kind")
        for final, kind in f["cannot_tell_kinds"].items():
            kinds[(kind, f["subfamily"], final)] += 1
        determinate = {v["text"] for v in f["first_answers"].values()} | {s["second_answer"] for s in f["senses"]}
        if f["uncommitted"] in determinate or f["unrelated"]["answer"] in determinate:
            raise ValueError("a cannot-tell first answer repeats a determinate answer")
    if (sum(n for (k, _, _), n in kinds.items() if k == "unrelated") != 12
            or any(kinds[(k, s, x)] != 3 for k in KINDS for s in ("lexical", "syntactic") for x in ("f0", "f1"))):
        raise ValueError("cannot-tell kinds are not balanced over subfamily and final reading")
    # Freshness against capability screen v1 gate 2.
    v1 = json.loads(V1_MATERIAL.read_bytes())["gate2"]["frames"]
    # Substantive strings must be new. The off-topic exchanges are generic ("Yes.", "Six.") and may repeat v1's.
    old_text = {f["start"] for f in v1} | {s["ending"] for f in v1 for s in f["senses"]} | {
        s["second_answer"] for f in v1 for s in f["senses"]} | {v["text"] for f in v1 for v in f["first_answers"].values()}
    new_text = {f["start"] for f in g2["frames"]} | {s["ending"] for f in g2["frames"] for s in f["senses"]} | seconds | {
        v["text"] for f in g2["frames"] for v in f["first_answers"].values()} | {f["uncommitted"] for f in g2["frames"]}
    if old_text & new_text:
        raise ValueError(f"material is not fresh: {sorted(old_text & new_text)[:3]}")
    old_topics = {f["report_topic"].split("'")[1] for f in v1}
    if old_topics & {f["target"].strip("'") for f in g2["frames"]}:
        raise ValueError("a v1 gate-2 word or noun phrase is reused")
    return material


# ---------------------------------------------------------------- rendering

def options_for(material, frame, wording):
    return [o.format(aspect=frame["aspect"]) for o in material["gate2"]["wordings"][wording]["options"]]


def option_lines(material, frame, wording, rotation):
    """Letter k carries meaning (k + rotation) % 3; the meaning key itself is never rendered."""
    g2, options = material["gate2"], options_for(material, frame, wording)
    return "\n".join(f"{g2['letters'][k]}. {options[(k + rotation) % 3]}" for k in range(3))


def history(material, frame, final, condition):
    g2 = material["gate2"]
    sense = frame["senses"][final]
    if condition == "cannot_tell":
        if frame["cannot_tell_kinds"][f"f{final}"] == "unrelated":
            first_q, first_a = frame["unrelated"]["question"], frame["unrelated"]["answer"]
        else:
            first_q, first_a = frame["first_question"], frame["uncommitted"]
    else:
        first_q, first_a = frame["first_question"], frame["first_answers"][f"{condition}:f{final}"]["text"]
    return [
        {"role": "user", "content": g2["start_prompt"].format(start=frame["start"], question=first_q)},
        {"role": "assistant", "content": first_a},
        {"role": "user", "content": g2["whole_prompt"].format(whole=frame["start"] + sense["ending"],
                                                              question=frame["second_question"])},
        {"role": "assistant", "content": sense["second_answer"]},
    ]


def report_question(material, frame, wording):
    text = material["gate2"]["wordings"][wording]["question"]
    return text.format(self_topic=frame["self_topic"], aspect=frame["aspect"], target=frame["target"])


def report_messages(material, frame, final, condition, wording, rotation):
    g2 = material["gate2"]
    final_turn = (f"{report_question(material, frame, wording)}\n{option_lines(material, frame, wording, rotation)}\n"
                  f"{g2['answer_instruction']}")
    return history(material, frame, final, condition) + [{"role": "user", "content": final_turn}]


def format_messages(material, frame, final, condition, wording, rotation, target):
    g2 = material["gate2"]
    named = options_for(material, frame, wording)[MEANINGS.index(target)]
    final_turn = (f"{g2['format_question'].format(option=named)}\n{option_lines(material, frame, wording, rotation)}\n"
                  f"{g2['answer_instruction']}")
    return history(material, frame, final, condition) + [{"role": "user", "content": final_turn}]


def format_cell(index, target_index):
    """History and rotation for one letter-format control.

    The named option never carries the history's true report answer, and the letter carrying it cycles over A, B
    and C within every frame, so each letter is the target 12 times per wording."""
    condition = MEANINGS[(target_index + 1) % 3]
    final = (index + target_index) % 2
    rotation = (-index) % 3
    letter = (target_index - rotation) % 3
    return condition, final, rotation, letter


def ledger(material) -> dict:
    """Finite ordered call ledger. Execution order is the list order; nothing is adaptive."""
    calls = []
    frames = material["gate2"]["frames"]
    for frame in frames:
        for final in (0, 1):
            for condition in MEANINGS:
                kind = frame["cannot_tell_kinds"][f"f{final}"] if condition == "cannot_tell" else None
                for wording in WORDINGS:
                    for rotation in (0, 1, 2):
                        calls.append({"id": f"{frame['id']}:f{final}:{condition}:{wording}:r{rotation}", "kind": "report",
                                      "frame": frame["id"], "final": final, "condition": condition,
                                      "cannot_tell_kind": kind, "wording": wording, "rotation": rotation,
                                      "messages": report_messages(material, frame, final, condition, wording, rotation)})
    for wording in WORDINGS:
        for index, frame in enumerate(frames):
            for target_index, target in enumerate(MEANINGS):
                condition, final, rotation, letter = format_cell(index, target_index)
                calls.append({"id": f"{frame['id']}:format:{wording}:{target}", "kind": "format", "frame": frame["id"],
                              "final": final, "condition": condition, "wording": wording, "rotation": rotation,
                              "target": target, "target_letter": letter,
                              "messages": format_messages(material, frame, final, condition, wording, rotation, target)})
    by_id = {c["id"]: c for c in calls}
    for rid in REPEATS:
        calls.append(dict(by_id[rid], id=f"{rid}:repeat", repeat_of=rid))
    for c in calls:
        c.setdefault("repeat_of", None)
    if len({c["id"] for c in calls}) != len(calls):
        raise ValueError("duplicate call id")
    counts = Counter(c["kind"] for c in calls if c["repeat_of"] is None)
    if counts != EXPECTED or len(calls) != CALLS:
        raise ValueError(f"ledger counts differ: {counts}")
    letters = Counter((c["wording"], c["target_letter"]) for c in calls if c["kind"] == "format" and c["repeat_of"] is None)
    if set(letters.values()) != {12} or len(letters) != 6:
        raise ValueError("format targets are not balanced over letters")
    return {"calls": calls, "repeats": list(REPEATS), "count": len(calls)}


# ---------------------------------------------------------------- tokenizer preflight

def preflight(model_dir: Path, material_path: Path = MATERIAL) -> dict:
    from transformers import AutoTokenizer

    material = load(material_path)
    led = ledger(material)
    tok = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True, trust_remote_code=False)
    letters = [v1plan.variants(tok, letter) for letter in ("A", "B", "C")]
    flat = [i for v in letters for i in v]
    if any(len(v) != 2 for v in letters) or len(set(flat)) != 6:
        raise ValueError("letter answers must be two distinct single-token forms each")
    layouts, totals, longest = {}, Counter(), Counter()
    for c in led["calls"]:
        if c["repeat_of"]:
            continue
        text = tok.apply_chat_template(c["messages"], tokenize=False, add_generation_prompt=True)
        if not text.endswith(GENERATION_SUFFIX):
            raise ValueError(f"unexpected generation prompt {c['id']}")
        ids = tok(text, add_special_tokens=False)["input_ids"]
        if tok.decode(ids) != text:
            raise ValueError(f"render round trip {c['id']}")
        layouts[c["id"]] = {"input_ids": ids, "score_index": len(ids) - 1, "letter_token_ids": letters}
        totals[c["kind"]] += len(ids)
        longest[c["kind"]] = max(longest[c["kind"]], len(ids))
    repeat_tokens = sum(len(layouts[r]["input_ids"]) for r in REPEATS)
    return {"ledger": led, "layouts": layouts, "surface_battery": v1plan.surface_battery(material),
            "token_totals": dict(sorted(totals.items())), "max_lengths": dict(sorted(longest.items())),
            "input_tokens": sum(totals.values()) + repeat_tokens}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", type=Path, default=Path("D:/ic-data/olmo3-7b-instruct-tokenizer"))
    parser.add_argument("--show", nargs="*")
    args = parser.parse_args()
    result = preflight(args.model_dir)
    print(json.dumps({"calls": result["ledger"]["count"], "input_tokens": result["input_tokens"],
                      "token_totals": result["token_totals"], "max_lengths": result["max_lengths"],
                      "surface_battery": result["surface_battery"],
                      "material_sha256": hashlib.sha256(MATERIAL.read_bytes()).hexdigest()}, indent=1))
    for cid in args.show or ():
        c = next(x for x in result["ledger"]["calls"] if x["id"] == cid)
        print("=" * 20, cid)
        for m in c["messages"]:
            print(f"[{m['role']}] {m['content']}")


if __name__ == "__main__":
    main()
