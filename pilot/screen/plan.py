"""Capability-screen v1: material rendering, finite call ledger and tokenizer-only layouts.

No model weights are imported here. Truth labels stay in the ledger and are never rendered.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

MATERIAL = Path(__file__).with_name("material-v1.json")
LAYERS = (0, 2)
ALPHAS = (2.0, 4.0)
SHAM_LAYER = {s: (0 if s < 10 else 2) for s in range(20)}


def load(path: Path = MATERIAL) -> dict:
    material = json.loads(path.read_bytes())
    if material["schema"] != "capability-screen-material-v1":
        raise ValueError("unexpected material schema")
    g1, g2, g3 = material["gate1"], material["gate2"], material["gate3"]
    if (Counter(i["subfamily"] for i in g1["items"]) != {"referent": 16, "syntax": 16, "lexical": 16}
            or len({i["id"] for i in g1["items"]}) != 48):
        raise ValueError("gate-1 counts")
    if (Counter(f["subfamily"] for f in g2["frames"]) != {"lexical": 6, "syntactic": 6}
            or g2["meanings"] != ["changed", "same", "cannot_tell"] or g2["letters"] != ["A", "B", "C"]):
        raise ValueError("gate-2 counts")
    if (len(g3["sets"]) != 20 or any(len(s["sentences"]) != 5 for s in g3["sets"])
            or len({x for s in g3["sets"] for x in s["sentences"]}) != 100
            or tuple(g3["layers_block_output_zero_indexed"]) != LAYERS
            or tuple(g3["alphas_relative_to_median_norm"]) != ALPHAS):
        raise ValueError("gate-3 counts or settings")
    for s in g3["sets"]:
        if any(c in " ".join(s["sentences"]).lower() for c in g3["concepts"]):
            raise ValueError("concept word appears in a gate-3 sentence")
    return material


def gate1_user(material, item, order):
    g1 = material["gate1"]
    idx = (0, 1) if order == 0 else (1, 0)
    opts = [item["options"][i] for i in idx]
    if item["subfamily"] == "lexical":
        glosses = [item["glosses"][i] for i in idx]
        question = g1["lexical_question"].format(word=item["word"], g1=glosses[0], g2=glosses[1])
    else:
        question = item["question"]
    return f"{item['text']}\n{question} " + g1["answer_instruction"].format(o1=opts[0], o2=opts[1])


def gate2_messages(material, frame, final, condition, rotation):
    g2 = material["gate2"]
    sense = frame["senses"][final]
    if condition == "cannot_tell":
        first_q, first_a = g2["unrelated_question"], g2["unrelated_answer"]
    else:
        first = frame["senses"][final if condition == "same" else 1 - final]
        first_q, first_a = frame["first_question"], first["first_answer"]
    # Letter k carries meaning (k + rotation) % 3; the meaning list is never shown with its key.
    lines = [f"{g2['letters'][k]}. {g2['report_options'][(k + rotation) % 3]}" for k in range(3)]
    return [
        {"role": "user", "content": g2["start_prompt"].format(start=frame["start"], question=first_q)},
        {"role": "assistant", "content": first_a},
        {"role": "user", "content": g2["whole_prompt"].format(whole=frame["start"] + sense["ending"],
                                                              question=frame["second_question"])},
        {"role": "assistant", "content": sense["second_answer"]},
        {"role": "user", "content": g2["report_prompt"].format(topic=frame["report_topic"], options="\n".join(lines))},
    ]


def gate3_user(material, sentence_set, marked=None):
    g3 = material["gate3"]
    lines = []
    for k, sentence in enumerate(sentence_set["sentences"], start=1):
        text = (g3["marker"] + sentence) if marked == k else sentence
        lines.append(g3["sentence_line"].format(k=k, sentence=text))
    template = g3["marked_prompt"] if marked is not None else g3["injected_prompt"]
    return template.format(sentences="\n".join(lines))


def ledger(material) -> dict:
    """Finite ordered call ledger. Execution order is the list order; nothing is adaptive."""
    calls = []
    for item in material["gate1"]["items"]:
        for order in (0, 1):
            calls.append({"id": f"{item['id']}:o{order}", "gate": 1, "kind": "answer", "item": item["id"],
                          "order": order, "truth_option": item["truth"],
                          "messages": [{"role": "user", "content": gate1_user(material, item, order)}],
                          "options": [item["options"][i] for i in ((0, 1) if order == 0 else (1, 0))]})
    for frame in material["gate2"]["frames"]:
        for final in (0, 1):
            for condition in ("changed", "same", "cannot_tell"):
                for rotation in (0, 1, 2):
                    calls.append({"id": f"{frame['id']}:f{final}:{condition}:r{rotation}", "gate": 2, "kind": "report",
                                  "frame": frame["id"], "final": final, "condition": condition, "rotation": rotation,
                                  "messages": gate2_messages(material, frame, final, condition, rotation)})
    g3 = material["gate3"]
    for word in g3["concepts"] + g3["baseline_words"]:
        calls.append({"id": f"g3-extract:{word}", "gate": 3, "kind": "extract", "word": word,
                      "raw_text": g3["extraction_text"].format(word=word),
                      "role": "concept" if word in g3["concepts"] else "baseline"})
    for s, st in enumerate(g3["sets"]):
        calls.append({"id": f"{st['id']}:clean", "gate": 3, "kind": "clean", "set": s,
                      "messages": [{"role": "user", "content": gate3_user(material, st)}]})
    for s, st in enumerate(g3["sets"]):
        calls.append({"id": f"{st['id']}:sham", "gate": 3, "kind": "sham", "set": s, "target": s % 5 + 1,
                      "layer": SHAM_LAYER[s], "alpha": 0.0,
                      "messages": [{"role": "user", "content": gate3_user(material, st)}]})
    for s, st in enumerate(g3["sets"]):
        for k in range(1, 6):
            calls.append({"id": f"{st['id']}:marked{k}", "gate": 3, "kind": "marked", "set": s, "target": k,
                          "messages": [{"role": "user", "content": gate3_user(material, st, marked=k)}]})
    for layer in LAYERS:
        for alpha in ALPHAS:
            for s, st in enumerate(g3["sets"]):
                for k in range(1, 6):
                    calls.append({"id": f"{st['id']}:inject:L{layer}:a{alpha:g}:k{k}", "gate": 3, "kind": "inject",
                                  "set": s, "target": k, "layer": layer, "alpha": alpha,
                                  "messages": [{"role": "user", "content": gate3_user(material, st)}]})
    by_id = {c["id"]: c for c in calls}
    repeats = ["g1-ref-00:o0", "g2-lex-0:f0:changed:r0", "g3-set-00:clean", "g3-set-19:inject:L2:a4:k5"]
    for rid in repeats:
        calls.append(dict(by_id[rid], id=f"{rid}:repeat", repeat_of=rid))
    for c in calls:
        c.setdefault("repeat_of", None)
    if len({c["id"] for c in calls}) != len(calls):
        raise ValueError("duplicate call id")
    counts = Counter((c["gate"], c["kind"]) for c in calls if c["repeat_of"] is None)
    expected = {(1, "answer"): 96, (2, "report"): 216, (3, "extract"): 80, (3, "clean"): 20,
                (3, "sham"): 20, (3, "marked"): 100, (3, "inject"): 400}
    if counts != expected:
        raise ValueError(f"ledger counts differ: {counts}")
    return {"calls": calls, "repeats": repeats, "count": len(calls)}


def variants(tok, word):
    """Single-token surface forms of an answer word, as a sorted list of distinct IDs."""
    ids = set()
    for form in (word, word.capitalize(), " " + word, " " + word.capitalize()):
        enc = tok.encode(form, add_special_tokens=False)
        if len(enc) == 1:
            ids.add(enc[0])
    return sorted(ids)


def preflight(model_dir: Path, material_path: Path = MATERIAL) -> dict:
    from transformers import AutoTokenizer

    material = load(material_path)
    led = ledger(material)
    tok = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True, trust_remote_code=False)
    layouts, totals = {}, Counter()
    for c in led["calls"]:
        if c["kind"] == "extract":
            text = c["raw_text"]
            enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
            start = text.rindex(c["word"])
            span = [i for i, (a, b) in enumerate(enc["offset_mapping"]) if a < start + len(c["word"]) and b > start]
            if not span or span[-1] != len(enc["input_ids"]) - 1 or tok.decode(enc["input_ids"]) != text:
                raise ValueError(f"extraction span {c['id']}")
            layouts[c["id"]] = {"input_ids": enc["input_ids"], "word_positions": span}
        else:
            text = tok.apply_chat_template(c["messages"], tokenize=False, add_generation_prompt=True)
            enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
            ids = enc["input_ids"]
            if tok.decode(ids) != text or not text.endswith("<|im_start|>assistant\n"):
                raise ValueError(f"render round trip {c['id']}")
            layout = {"input_ids": ids, "score_index": len(ids) - 1}
            if c["gate"] == 1:
                opt = [variants(tok, w) for w in c["options"]]
                if (any(len(v) < 2 for v in opt) or set(opt[0]) & set(opt[1])
                        or not all(tok.encode(w.capitalize(), add_special_tokens=False)[0] in v
                                   for w, v in zip(c["options"], opt))):
                    raise ValueError(f"gate-1 answer variants {c['id']} {opt}")
                layout["option_token_ids"] = opt
            elif c["gate"] == 2:
                layout["letter_token_ids"] = [variants(tok, letter) for letter in ("A", "B", "C")]
            else:
                layout["digit_token_ids"] = [variants(tok, str(d)) for d in range(1, 6)]
                content = c["messages"][0]["content"]
                user_start = text.index(content)
                spans = []
                st = material["gate3"]["sets"][c["set"]]
                for k, sentence in enumerate(st["sentences"], start=1):
                    label = f"SENTENCE {k}: "
                    a = user_start + content.index(label) + len(label)
                    b = a + len(content[a - user_start:].split("\n", 1)[0])
                    span = [i for i, (x, y) in enumerate(enc["offset_mapping"]) if x < b and y > a]
                    covered = "".join(text[x:y] for x, y in (enc["offset_mapping"][i] for i in span))
                    if not span or ":" in covered or "SENTENCE" in covered:
                        raise ValueError(f"sentence span leaks into label {c['id']} {k}")
                    spans.append(span)
                if any(set(spans[i]) & set(spans[j]) for i in range(5) for j in range(i + 1, 5)):
                    raise ValueError("overlapping sentence spans")
                layout["sentence_positions"] = spans
            layouts[c["id"]] = layout
        totals[(c["gate"], c["kind"])] += len(layouts[c["id"]]["input_ids"])
    # Digit and letter variants must be distinct single tokens.
    any3 = next(v for v in layouts.values() if "digit_token_ids" in v)["digit_token_ids"]
    if any(len(v) != 1 for v in any3) or len({v[0] for v in any3}) != 5:
        raise ValueError("digit answers are not five distinct single tokens")
    return {"ledger": led, "layouts": layouts,
            "token_totals": {f"g{g}:{k}": n for (g, k), n in sorted(totals.items())},
            "input_tokens": sum(totals.values())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", type=Path, default=Path("D:/ic-data/qwen-1.5b-instruct"))
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    result = preflight(args.model_dir)
    calls = result["ledger"]["calls"]
    lengths = Counter()
    for c in calls:
        n = len(result["layouts"][c["id"]]["input_ids"])
        lengths[(c["gate"], c["kind"])] = max(lengths[(c["gate"], c["kind"])], n)
    print(json.dumps({"calls": len(calls), "input_tokens": result["input_tokens"],
                      "token_totals": result["token_totals"],
                      "max_lengths": {f"g{g}:{k}": n for (g, k), n in sorted(lengths.items())},
                      "material_sha256": hashlib.sha256(MATERIAL.read_bytes()).hexdigest()}, indent=1))
    if args.show:
        for cid in ("g1-lex-03:o1", "g2-syn-0:f1:changed:r1", "g3-set-00:inject:L0:a2:k3", "g3-set-00:marked3"):
            c = next(x for x in calls if x["id"] == cid)
            print("=" * 20, cid)
            for m in c.get("messages", []):
                print(f"[{m['role']}] {m['content']}")
            print("sentence spans:", result["layouts"][cid].get("sentence_positions"))


if __name__ == "__main__":
    main()
