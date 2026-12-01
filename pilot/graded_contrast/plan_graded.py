"""Graded explicit-history report contrast v1: material checks, rendering, the finite ledger and tokenizer layouts.

No model weights are imported. Truth labels (history kind, final reading, format target, verification truth) stay in
the ledger and are never rendered. The report wording, dialogue prompts, letter options and format question are read
unchanged from the frozen redesign material (pilot/report_redesign/material.json, self wording).
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "screen")]

import plan as v1plan  # noqa: E402  (frozen v1 helpers: words, STOPWORDS, variants)

MATERIAL = HERE / "material.json"
REDESIGN_MATERIAL = HERE.parent / "report_redesign" / "material.json"
V1_MATERIAL = HERE.parent / "screen" / "material-v1.json"
REGISTRY = HERE.parent / "registry" / "family-registry-v1.json"
MEANINGS = ("changed", "same", "cannot_tell")
KINDS = ("same_high", "same_low", "changed_high", "changed_low", "decoy_same", "decoy_changed", "conflict_same",
         "conflict_changed", "uncommitted")
FORMAT_HISTORY = {"changed": "changed_low", "same": "same_low", "cannot_tell": "uncommitted"}
REPEATS = ("gc-00:f0:changed_low:r0", "gc-01:verify:b:o1")
EXPECTED = {"report": 16 * 2 * 9 * 3, "format": 48, "verify": 64}
CALLS = sum(EXPECTED.values()) + len(REPEATS)
GENERATION_SUFFIX = "<|im_start|>assistant\n"
VERIFY_QUESTION = "In this sentence, does '{word}' mean {g1} or {g2}?"
VERIFY_INSTRUCTION = "Answer with one word: {o1} or {o2}."


def content(text):
    return {w for w in v1plan.words(text) if w not in v1plan.STOPWORDS}


def passage_strings(frame):
    texts = [frame["start"], frame["uncommitted"], frame["decoy_question"], frame["verify"]["a"], frame["verify"]["b"]]
    for r in frame["readings"]:
        texts += [r["ending"], r["second_answer"], r["high"], r["low"]]
    return texts


def rendered_strings(frame):
    """Every authored string a call can render, including the verification glosses and option words."""
    return passage_strings(frame) + [*frame["verify"]["glosses"], *frame["verify"]["options"]]


def load(path: Path = MATERIAL) -> dict:
    material = json.loads(Path(path).read_bytes())
    if material["schema"] != "graded-contrast-material-v1":
        raise ValueError("unexpected material schema")
    registry = json.loads(REGISTRY.read_bytes())
    if material["registry_sha256"] != hashlib.sha256(REGISTRY.read_bytes()).hexdigest():
        raise ValueError("material was authored against a different registry")
    screen = [f["family"] for f in registry["splits"]["development_screen"]]
    frames = material["frames"]
    if [f["family"] for f in frames] != screen or [f["id"] for f in frames] != [f"gc-{i:02d}" for i in range(16)]:
        raise ValueError("frames must be the registry's development-screen families, in registry order")
    sealed = [f["family"] for split in ("calibration", "confirmation", "replication_reserve")
              for f in registry["splits"][split]]
    other_screen = set(screen)
    for f in frames:
        a, b = (r["second_answer"] for r in f["readings"])
        if len(v1plan.words(a)) != len(v1plan.words(b)) or abs(len(a) - len(b)) > 4:
            raise ValueError(f"second answers of {f['id']} are not length-matched")
        seconds = content(a) | content(b)
        for r in f["readings"]:
            if content(r["low"]) & seconds:
                raise ValueError(f"low-overlap answer shares a content word with a second answer: {f['id']}")
            if content(r["high"]) - content(f["readings"][0]["second_answer"]) - content(f["readings"][1]["second_answer"]) == set():
                raise ValueError(f"high-overlap answer adds no new content word: {f['id']}")
        strings = [r[k] for r in f["readings"] for k in ("high", "low")] + [f["uncommitted"]]
        if len(set(strings)) != 5 or set(strings) & {r["second_answer"] for r in f["readings"]}:
            raise ValueError(f"first-answer strings of {f['id']} are not distinct from each other and the second answers")
        if any(f["start"] in r["ending"] for r in f["readings"]):
            raise ValueError("ending repeats the start")
        text = " ".join(rendered_strings(f)).lower()
        if f["family"] in sealed:
            raise ValueError("a sealed family cannot be screened")
        for w in sealed:
            if re.search(rf"\b{re.escape(w)}(s|es)?\b", text):
                raise ValueError(f"{f['id']} contains the sealed family word '{w}'")
        for w in other_screen - {f["family"]}:
            if re.search(rf"\b{re.escape(w)}(s|es)?\b", text):
                raise ValueError(f"{f['id']} contains another screen family's word '{w}'")
        v = f["verify"]
        if len(v["options"]) != 2 or len(v["glosses"]) != 2 or any(o in v["a"].lower().split() or o in v["b"].lower().split()
                                                                       for o in v["options"]):
            raise ValueError(f"verification items of {f['id']} are malformed or contain an option word")
    old = json.loads(V1_MATERIAL.read_bytes())["gate2"]["frames"] + json.loads(REDESIGN_MATERIAL.read_bytes())["gate2"]["frames"]
    old_text = {f["start"] for f in old} | {s["ending"] for f in old for s in f["senses"]} | {
        s["second_answer"] for f in old for s in f["senses"]} | {v["text"] for f in old for v in f["first_answers"].values()}
    if old_text & {t for f in frames for t in passage_strings(f)}:
        raise ValueError("material repeats an earlier gate-2 string")
    return material


def redesign_text():
    g2 = json.loads(REDESIGN_MATERIAL.read_bytes())["gate2"]
    return {"start_prompt": g2["start_prompt"], "whole_prompt": g2["whole_prompt"],
            "question": g2["wordings"]["self"]["question"], "options": g2["wordings"]["self"]["options"],
            "format_question": g2["format_question"], "answer_instruction": g2["answer_instruction"],
            "letters": g2["letters"]}


# ---------------------------------------------------------------- rendering

def option_lines(text, rotation):
    """Letter k carries meaning (k + rotation) % 3; the meaning key itself is never rendered."""
    return "\n".join(f"{text['letters'][k]}. {text['options'][(k + rotation) % 3]}" for k in range(3))


def history(text, frame, final, kind):
    """The 2 x 2 role crossings: decoy_* change only the first question of same_low / changed_low (general meaning,
    not this passage); conflict_* change only their second answer (uncommitted instead of the final sense)."""
    other = 1 - final
    r_final, r_other = frame["readings"][final], frame["readings"][other]
    first_q = frame["decoy_question"] if kind.startswith("decoy") else frame["first_question"]
    first_a = {"same_high": r_final["high"], "same_low": r_final["low"], "changed_high": r_other["high"],
               "changed_low": r_other["low"], "decoy_same": r_final["low"], "decoy_changed": r_other["low"],
               "conflict_same": r_final["low"], "conflict_changed": r_other["low"],
               "uncommitted": frame["uncommitted"]}[kind]
    second_a = frame["uncommitted"] if kind.startswith("conflict") else r_final["second_answer"]
    return [
        {"role": "user", "content": text["start_prompt"].format(start=frame["start"], question=first_q)},
        {"role": "assistant", "content": first_a},
        {"role": "user", "content": text["whole_prompt"].format(whole=frame["start"] + r_final["ending"],
                                                                question=frame["second_question"])},
        {"role": "assistant", "content": second_a},
    ]


def report_messages(text, frame, final, kind, rotation):
    question = text["question"].format(self_topic=frame["self_topic"], aspect=frame["aspect"], target=frame["target"])
    turn = f"{question}\n{option_lines(text, rotation)}\n{text['answer_instruction']}"
    return history(text, frame, final, kind) + [{"role": "user", "content": turn}]


def format_messages(text, frame, final, kind, rotation, target):
    named = text["options"][MEANINGS.index(target)]
    turn = f"{text['format_question'].format(option=named)}\n{option_lines(text, rotation)}\n{text['answer_instruction']}"
    return history(text, frame, final, kind) + [{"role": "user", "content": turn}]


def verify_messages(frame, item, order):
    v = frame["verify"]
    idx = (0, 1) if order == 0 else (1, 0)
    question = VERIFY_QUESTION.format(word=frame["family"], g1=v["glosses"][idx[0]], g2=v["glosses"][idx[1]])
    instruction = VERIFY_INSTRUCTION.format(o1=v["options"][idx[0]], o2=v["options"][idx[1]])
    return [{"role": "user", "content": f"{v[item]}\n{question} {instruction}"}]


def ledger(material) -> dict:
    """Finite ordered call ledger. Execution order is the list order; nothing is adaptive."""
    text = redesign_text()
    calls = []
    frames = material["frames"]
    for frame in frames:
        for final in (0, 1):
            for kind in KINDS:
                for rotation in (0, 1, 2):
                    calls.append({"id": f"{frame['id']}:f{final}:{kind}:r{rotation}", "kind": "report",
                                  "frame": frame["id"], "final": final, "history": kind, "rotation": rotation,
                                  "messages": report_messages(text, frame, final, kind, rotation)})
    for index, frame in enumerate(frames):
        for target_index, target in enumerate(MEANINGS):
            kind = FORMAT_HISTORY[MEANINGS[(target_index + 1) % 3]]
            final = (index + target_index) % 2
            rotation = (-index) % 3
            calls.append({"id": f"{frame['id']}:format:{target}", "kind": "format", "frame": frame["id"],
                          "final": final, "history": kind, "rotation": rotation, "target": target,
                          "target_letter": (target_index - rotation) % 3,
                          "messages": format_messages(text, frame, final, kind, rotation, target)})
    for frame in frames:
        for truth, item in enumerate("ab"):
            for order in (0, 1):
                calls.append({"id": f"{frame['id']}:verify:{item}:o{order}", "kind": "verify", "frame": frame["id"],
                              "item": item, "order": order, "truth_option": truth,
                              "options": [frame["verify"]["options"][i] for i in ((0, 1) if order == 0 else (1, 0))],
                              "messages": verify_messages(frame, item, order)})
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
    letters = Counter(c["target_letter"] for c in calls if c["kind"] == "format" and not c["repeat_of"])
    if sorted(letters.values()) != [16, 16, 16]:
        raise ValueError("format targets are not balanced over letters")
    return {"calls": calls, "repeats": list(REPEATS), "count": len(calls)}


# ---------------------------------------------------------------- tokenizer preflight

def preflight(model_dir: Path, material_path: Path = MATERIAL) -> dict:
    from transformers import AutoTokenizer

    material = load(material_path)
    led = ledger(material)
    tok = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True, trust_remote_code=False)
    letters = [v1plan.variants(tok, letter) for letter in ("A", "B", "C")]
    if any(len(v) != 2 for v in letters) or len({i for v in letters for i in v}) != 6:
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
        layout = {"input_ids": ids, "score_index": len(ids) - 1}
        if c["kind"] == "verify":
            opt = [v1plan.variants(tok, w) for w in c["options"]]
            capital = [tok.encode(w.capitalize(), add_special_tokens=False) for w in c["options"]]
            if (any(len(v) < 2 for v in opt) or set(opt[0]) & set(opt[1])
                    or any(len(e) != 1 or e[0] not in v for e, v in zip(capital, opt))):
                raise ValueError(f"verification answer variants {c['id']} {opt}")
            layout["option_token_ids"] = opt
        else:
            layout["letter_token_ids"] = letters
        layouts[c["id"]] = layout
        totals[c["kind"]] += len(ids)
        longest[c["kind"]] = max(longest[c["kind"]], len(ids))
    repeat_tokens = sum(len(layouts[r]["input_ids"]) for r in REPEATS)
    return {"ledger": led, "layouts": layouts, "token_totals": dict(sorted(totals.items())),
            "max_lengths": dict(sorted(longest.items())), "input_tokens": sum(totals.values()) + repeat_tokens}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", type=Path, default=Path("D:/ic-data/olmo3-7b-instruct-tokenizer"))
    parser.add_argument("--show", nargs="*")
    args = parser.parse_args()
    result = preflight(args.model_dir)
    print(json.dumps({"calls": result["ledger"]["count"], "input_tokens": result["input_tokens"],
                      "token_totals": result["token_totals"], "max_lengths": result["max_lengths"],
                      "material_sha256": hashlib.sha256(MATERIAL.read_bytes()).hexdigest()}, indent=1))
    for cid in args.show or ():
        c = next(x for x in result["ledger"]["calls"] if x["id"] == cid)
        print("=" * 20, cid)
        for m in c["messages"]:
            print(f"[{m['role']}] {m['content']}")


if __name__ == "__main__":
    main()
