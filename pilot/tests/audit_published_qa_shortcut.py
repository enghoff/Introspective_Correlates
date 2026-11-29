"""One fixed, question-only shortcut on exposed pinned development artifacts."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess


PINS = {
    "data_csv/garden_path_samelen_readingcomp_contrastive.csv": "43fd4230002b3f37aed043e93a333e0dcf1404ef75a3155b52881655d83556ae",
    "data_csv/garden_path_readingcomp.csv": "74ffd0d537d3b84556fb45bec13a002ae904ca8ccdc20f6b3f38e4266f4bfd51",
}


def predict(question):
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be nonempty text")
    word = question.split()[0].casefold()
    return {"did": "No", "was": "Yes"}.get(word)


def summarize(pairs):
    records = [item for pair in pairs for item in pair]
    answered = [item for item in records if item["prediction"] is not None]
    correct = sum(item["prediction"] == item["expected"] for item in records)
    inverse_correct = sum(item["prediction"] != item["expected"] for item in answered)
    if correct + inverse_correct != len(answered):
        raise ValueError("Inverse control failed")
    return dict(questions=len(records), pairs=len(pairs), answered=len(answered),
                correct=correct, inverted_correct=inverse_correct,
                both_correct_pairs=sum(all(x["prediction"] == x["expected"] for x in pair) for pair in pairs),
                constant_yes_correct=sum(x["expected"] == "Yes" for x in records),
                first_words=dict(sorted(__import__('collections').Counter(x["first_word"] for x in records).items())))


def audit(root):
    if (predict("Did the courier arrive?") != "No" or
            predict("Was the parcel delivered?") != "Yes" or
            predict("Could the courier arrive?") is not None):
        raise ValueError("Literal predictor controls failed")
    try:
        predict("")
    except ValueError:
        pass
    else:
        raise ValueError("Empty-question control failed")
    datasets, events = [], []
    for name, expected_hash in PINS.items():
        raw = (root / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected_hash:
            raise ValueError(f"Input identity mismatch: {name}")
        reader = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""))
        header = next(reader)
        if len(header) not in (5, 7):
            raise ValueError("Invalid header width")
        groups = defaultdict(list)
        pairs = []
        for index, row in enumerate(reader):
            if len(row) != len(header) or row[1] not in ("True", "False"):
                raise ValueError(f"Malformed row: {name}:{index}")
            condition = row[0].split("_")[0]
            if condition not in ("NPS", "NPZ", "MVRR"):
                raise ValueError("Unknown construction")
            pair = []
            for question, expected in zip(row[-2:], ("No", "Yes"), strict=True):
                prediction = predict(question)
                item = dict(dataset=name, row=index, condition=condition,
                            ambiguity_flag=row[1], question_sha256=hashlib.sha256(question.encode()).hexdigest(),
                            first_word=question.split()[0].casefold(), prediction=prediction, expected=expected)
                pair.append(item)
                events.append(item)
            if len(pair) != 2 or {x["expected"] for x in pair} != {"No", "Yes"}:
                raise ValueError("Paired-label accounting failed")
            pairs.append(pair)
            groups[condition].append(pair)
        selected = [pair for pair in pairs if pair[0]["ambiguity_flag"] == "True"]
        datasets.append(dict(path=name, sha256=expected_hash, all_rows=summarize(pairs),
                             source_flag_true=summarize(selected),
                             constructions={k:summarize(v) for k,v in sorted(groups.items())}))
    primary = datasets[0]["all_rows"]
    complete = primary["questions"] > 0 and primary["correct"] == primary["questions"]
    return dict(datasets=datasets, primary_perfect_question_only=complete,
                unchanged_accuracy_qualifies_sentence_comprehension=False,
                natural_model_inference=False, supplied_labels_independently_truth_validated=False), events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("Preserve previous artifacts; use a new empty output directory")
    summary, events = audit(args.archive)
    protocol = Path("docs/published-qa-adaptation-v1.md").read_bytes()
    source = Path(__file__).read_bytes()
    serialized = "".join(json.dumps(x, sort_keys=True, allow_nan=False) + "\n" for x in events).encode()
    summary.update(source_sha256=hashlib.sha256(source).hexdigest(),
                   protocol_sha256=hashlib.sha256(protocol).hexdigest(),
                   events_sha256=hashlib.sha256(serialized).hexdigest(),
                   git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                   working_tree_dirty=bool(subprocess.check_output(["git", "status", "--porcelain"], text=True)))
    args.output.mkdir(parents=True)
    (args.output / "events.jsonl").write_bytes(serialized)
    (args.output / "source.py").write_bytes(source)
    (args.output / "protocol.md").write_bytes(protocol)
    encoded = (json.dumps(summary, indent=2, allow_nan=False) + "\n").encode()
    (args.output / "summary.json").write_bytes(encoded)
    print(encoded.decode(), end="")


if __name__ == "__main__":
    main()
