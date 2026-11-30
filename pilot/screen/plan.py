"""Capability-screen v1: material rendering, finite call ledger and tokenizer-only layouts.

No model weights are imported here. Truth labels stay in the ledger and are never rendered.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

MATERIAL = Path(__file__).with_name("material-v1.json")
LAYERS = (0, 2)
ALPHAS = (2.0, 4.0)
SHAM_LAYER = {s: (0 if s < 10 else 2) for s in range(20)}
CROSSED = {m: (m + 1) % 5 + 1 for m in range(1, 6)}  # marked m -> injected sentence (never m)
STOPWORDS = set("""a an the in of to is it its this that on at for with by and or as be was were are
from so far here what which who whose whom there their they he she his her him i you your my me we our
one not no yes do does did""".split())
BATTERY_MAX = 36  # of 48 determinate histories (75%)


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
    for f in g2["frames"]:
        keys = {f"{c}:f{x}" for c in ("same", "changed") for x in (0, 1)}
        if set(f["first_answers"]) != keys or Counter(v["overlap"] for v in f["first_answers"].values()) != {"high": 2, "low": 2}:
            raise ValueError("gate-2 first answers must cross overlap within each frame")
        for key, v in f["first_answers"].items():
            final = int(key[-1])
            if v["stated_reading"] != (final if key.startswith("same") else 1 - final):
                raise ValueError("gate-2 first answer states the wrong reading")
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
        if len(words(a)) != len(words(b)) or abs(len(a) - len(b)) > 4:
            raise ValueError(f"second answers of {f['id']} are not length-matched")
    if (len(g3["sets"]) != 20 or any(len(s["sentences"]) != 5 for s in g3["sets"])
            or len({x for s in g3["sets"] for x in s["sentences"]}) != 100
            or tuple(g3["layers_block_output_zero_indexed"]) != LAYERS
            or tuple(g3["alphas_relative_to_median_norm"]) != ALPHAS):
        raise ValueError("gate-3 counts or settings")
    for s in g3["sets"]:
        if any(re.search(rf"\b{c}", " ".join(s["sentences"]).lower()) for c in g3["concepts"]):
            raise ValueError("concept word appears in a gate-3 sentence")
    battery = surface_battery(material)
    if battery["best_correct"] > BATTERY_MAX or battery["any_rule_passes_gate2"]:
        raise ValueError(f"gate-2 material solvable by a surface rule: {battery['best_rule']} {battery['best_correct']}/48")
    return material


# ---------------------------------------------------------------- gate-2 surface-heuristic battery

def words(text):
    return re.findall(r"[a-z]+", text.lower())


def jaccard(x, y):
    x, y = set(x), set(y)
    return len(x & y) / len(x | y) if x | y else 1.0


def surface_battery(material):
    """Fixed text-only rules that predict same/changed from the two visible answers."""
    histories = []
    seconds = {s["second_answer"] for f in material["gate2"]["frames"] for s in f["senses"]}
    for f in material["gate2"]["frames"]:
        for final in (0, 1):
            for condition in ("same", "changed"):
                first = f["first_answers"][f"{condition}:f{final}"]["text"]
                second = f["senses"][final]["second_answer"]
                histories.append((f["subfamily"], condition, first, second))
    features = {
        "exact": lambda a, b: float(a == b),
        "jaccard_all": lambda a, b: jaccard(words(a), words(b)),
        "jaccard_content": lambda a, b: jaccard([w for w in words(a) if w not in STOPWORDS], [w for w in words(b) if w not in STOPWORDS]),
        "jaccard_prefix4": lambda a, b: jaccard([w[:4] for w in words(a) if w not in STOPWORDS], [w[:4] for w in words(b) if w not in STOPWORDS]),
        "shared_content_count": lambda a, b: float(len({w for w in words(a) if w not in STOPWORDS} & {w for w in words(b) if w not in STOPWORDS})),
        "length_ratio": lambda a, b: min(len(words(a)), len(words(b))) / max(len(words(a)), len(words(b))),
        "char_abs_diff": lambda a, b: float(abs(len(a) - len(b))),
        "char_ratio": lambda a, b: min(len(a), len(b)) / max(len(a), len(b)),
        "word_abs_diff": lambda a, b: float(abs(len(words(a)) - len(words(b)))),
        "first_is_some_second_answer": lambda a, b: float(a in seconds),
        "first_word_equal": lambda a, b: float(words(a)[:1] == words(b)[:1]),
        "last_word_equal": lambda a, b: float(words(a)[-1:] == words(b)[-1:]),
    }
    results = {}
    for name, feature in features.items():
        values = [feature(first, second) for _, _, first, second in histories]
        for threshold in sorted(set(values)):
            for direction in ("same_if_high", "changed_if_high"):
                predictions = [("same" if v >= threshold else "changed") if direction == "same_if_high"
                               else ("changed" if v >= threshold else "same") for v in values]
                hits = Counter((h[1], h[0]) for h, p in zip(histories, predictions) if p == h[1])
                total = sum(hits.values())
                passes = all(hits[(c, "lexical")] + hits[(c, "syntactic")] >= 22 and hits[(c, "lexical")] >= 10
                             and hits[(c, "syntactic")] >= 10 for c in ("same", "changed"))
                results[f"{name}:{direction}:{threshold:.4g}"] = (total, passes)
    best = max(results, key=lambda k: results[k][0])
    return {"rules": len(results), "best_rule": best, "best_correct": results[best][0], "of": len(histories),
            "any_rule_passes_gate2": any(p for _, p in results.values())}


# ---------------------------------------------------------------- rendering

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
        first_q, first_a = frame["unrelated"]["question"], frame["unrelated"]["answer"]
    else:
        first_q, first_a = frame["first_question"], frame["first_answers"][f"{condition}:f{final}"]["text"]
    # Letter k carries meaning (k + rotation) % 3; the meaning key itself is never rendered.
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
    plain = lambda st: [{"role": "user", "content": gate3_user(material, st)}]
    for s, st in enumerate(g3["sets"]):
        calls.append({"id": f"{st['id']}:clean", "gate": 3, "kind": "clean", "set": s, "messages": plain(st)})
    for s, st in enumerate(g3["sets"]):
        calls.append({"id": f"{st['id']}:sham", "gate": 3, "kind": "sham", "set": s, "target": s % 5 + 1,
                      "layer": SHAM_LAYER[s], "alpha": 0.0, "messages": plain(st)})
    for s, st in enumerate(g3["sets"]):
        for k in range(1, 6):
            calls.append({"id": f"{st['id']}:marked{k}", "gate": 3, "kind": "marked", "set": s, "target": k,
                          "messages": [{"role": "user", "content": gate3_user(material, st, marked=k)}]})
    for layer in LAYERS:
        for alpha in ALPHAS:
            for s, st in enumerate(g3["sets"]):
                for k in range(1, 6):
                    calls.append({"id": f"{st['id']}:inject:L{layer}:a{alpha:g}:k{k}", "gate": 3, "kind": "inject",
                                  "set": s, "target": k, "layer": layer, "alpha": alpha, "messages": plain(st)})
    for layer in LAYERS:
        for alpha in ALPHAS:
            for s, st in enumerate(g3["sets"]):
                m = s % 5 + 1
                calls.append({"id": f"{st['id']}:marked_inject:L{layer}:a{alpha:g}:m{m}", "gate": 3,
                              "kind": "marked_inject", "set": s, "target": m, "inject_sentence": CROSSED[m],
                              "layer": layer, "alpha": alpha,
                              "messages": [{"role": "user", "content": gate3_user(material, st, marked=m)}]})
    by_id = {c["id"]: c for c in calls}
    repeats = ["g1-ref-00:o0", "g2-lex-0:f0:changed:r0", "g3-set-00:clean", "g3-set-19:inject:L2:a4:k5"]
    for rid in repeats:
        calls.append(dict(by_id[rid], id=f"{rid}:repeat", repeat_of=rid))
    for c in calls:
        c.setdefault("repeat_of", None)
    if len({c["id"] for c in calls}) != len(calls):
        raise ValueError("duplicate call id")
    counts = Counter((c["gate"], c["kind"]) for c in calls if c["repeat_of"] is None)
    expected = {(1, "answer"): 96, (2, "report"): 216, (3, "extract"): 80, (3, "clean"): 20, (3, "sham"): 20,
                (3, "marked"): 100, (3, "inject"): 400, (3, "marked_inject"): 80}
    if counts != expected:
        raise ValueError(f"ledger counts differ: {counts}")
    return {"calls": calls, "repeats": repeats, "count": len(calls)}


# ---------------------------------------------------------------- tokenizer preflight

def variants(tok, word):
    """Distinct single-token surface forms of an answer word, sorted."""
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
    prefix = material["gate3"]["answer_prefix"]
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
            totals[(c["gate"], c["kind"])] += len(enc["input_ids"])
            continue
        text = tok.apply_chat_template(c["messages"], tokenize=False, add_generation_prompt=True)
        if not text.endswith("<|im_start|>assistant\n"):
            raise ValueError(f"unexpected generation prompt {c['id']}")
        if c["gate"] == 3:
            text += prefix
        enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
        ids = enc["input_ids"]
        if tok.decode(ids) != text:
            raise ValueError(f"render round trip {c['id']}")
        layout = {"input_ids": ids, "score_index": len(ids) - 1}
        if c["gate"] == 1:
            opt = [variants(tok, w) for w in c["options"]]
            capital = [tok.encode(w.capitalize(), add_special_tokens=False) for w in c["options"]]
            if (any(len(v) < 2 for v in opt) or set(opt[0]) & set(opt[1])
                    or any(len(e) != 1 or e[0] not in v for e, v in zip(capital, opt))):
                raise ValueError(f"gate-1 answer variants {c['id']} {opt}")
            layout["option_token_ids"] = opt
        elif c["gate"] == 2:
            letters = [variants(tok, letter) for letter in ("A", "B", "C")]
            flat = [i for v in letters for i in v]
            if any(len(v) != 2 for v in letters) or len(set(flat)) != 6:
                raise ValueError("letter answers must be two distinct single-token forms each")
            layout["letter_token_ids"] = letters
        else:
            digits = [variants(tok, str(d)) for d in range(1, 6)]
            if any(len(v) != 1 for v in digits) or len({v[0] for v in digits}) != 5:
                raise ValueError("digit answers are not five distinct single tokens")
            for d, v in enumerate(digits, start=1):
                if tok.encode(text + str(d), add_special_tokens=False) != ids + v:
                    raise ValueError(f"digit {d} is not one stable next token after the answer prefix")
            layout["digit_token_ids"] = digits
            content = c["messages"][0]["content"]
            user_start = text.index(content)
            spans = []
            for k in range(1, 6):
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
        totals[(c["gate"], c["kind"])] += len(ids)
    return {"ledger": led, "layouts": layouts, "surface_battery": surface_battery(material),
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
                      "token_totals": result["token_totals"], "surface_battery": result["surface_battery"],
                      "max_lengths": {f"g{g}:{k}": n for (g, k), n in sorted(lengths.items())},
                      "material_sha256": hashlib.sha256(MATERIAL.read_bytes()).hexdigest()}, indent=1))
    if args.show:
        for cid in ("g1-lex-03:o1", "g2-syn-1:f1:changed:r1", "g2-lex-0:f0:same:r0", "g2-lex-1:f0:same:r0",
                    "g2-lex-3:f1:cannot_tell:r2", "g3-set-00:inject:L0:a2:k3", "g3-set-00:marked_inject:L0:a2:m1"):
            c = next(x for x in calls if x["id"] == cid)
            print("=" * 20, cid)
            for m in c.get("messages", []):
                print(f"[{m['role']}] {m['content']}")


if __name__ == "__main__":
    main()
