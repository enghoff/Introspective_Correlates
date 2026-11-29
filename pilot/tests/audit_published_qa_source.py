"""Bounded, model-free audit of a pinned public QA implementation.

External modules are never imported. Hash-bound AST slices run only against
finite API stubs; this does not test real tokenization, CUDA or model behavior.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from contextlib import nullcontext, redirect_stdout
import csv
import hashlib
import io
import json
from pathlib import Path
from types import SimpleNamespace


PINS = {
    "readingcomp_evaluation.py": "2489ea179546b8751a34e707bfdc29efdce4ff882581a49f99e4783fee424857",
    "tree.json": "0ca21c46bf4c86179af11b69ed07b62b2fb09ec79e1f224a9d2f76a1ed204b90",
    "data_csv/garden_path_readingcomp.csv": "74ffd0d537d3b84556fb45bec13a002ae904ca8ccdc20f6b3f38e4266f4bfd51",
    "data_csv/garden_path_samelen_readingcomp_contrastive.csv": "43fd4230002b3f37aed043e93a333e0dcf1404ef75a3155b52881655d83556ae",
}


class TensorStub:
    def __init__(self, values):
        self.values = tuple(values)
        self.shape = (1, len(self.values))

    def to(self, device):
        assert device == "cuda"
        return self

    def __eq__(self, other):
        return isinstance(other, TensorStub) and self.values == other.values


class TokenizerStub:
    def __init__(self, multi_answer=False):
        self.calls = []
        self.multi_answer = multi_answer

    def __call__(self, text, return_tensors="pt", add_special_tokens=True):
        assert return_tensors == "pt"
        self.calls.append((text, add_special_tokens))
        if text in (" No", " Yes"):
            values = [0 if text == " No" else 1]
            if self.multi_answer:
                values.append(2)
        else:
            values = ([3] if add_special_tokens else []) + [4]
        return SimpleNamespace(input_ids=TensorStub(values))


def compile_slice(nodes, namespace):
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), "<pinned-author-slice>", "exec"), namespace)


def accounting(nodes, examples):
    output = io.StringIO()
    calls = []

    def stipulated_eval(*args, **kwargs):
        calls.append(args[1])
        return True, 1.0

    namespace = dict(
        examples=examples, num_examples=len(examples), tokenizer=TokenizerStub(),
        model=None, ablate_features=None, dictionaries=None,
        eval_example=stipulated_eval,
        tqdm=lambda values, **kwargs: values,
        torch=SimpleNamespace(cat=lambda parts, dim: parts),
    )
    with redirect_stdout(output):
        compile_slice(nodes, namespace)
    evaluated = sum(bool(x["ambiguous"]) for x in examples)
    assert len(calls) == evaluated == namespace["correct"]
    assert sum(namespace["total_condition"].values()) == evaluated
    console = output.getvalue()
    assert f"Overall Accuracy: {evaluated / len(examples):.2f}" in console
    return dict(
        loaded_questions=len(examples), evaluated_questions=evaluated,
        correct_stipulated_questions=namespace["correct"],
        author_overall_accuracy=namespace["correct"] / len(examples),
        evaluated_accuracy=namespace["correct"] / evaluated,
        author_overall_logit_difference=namespace["total_logit_diff"] / len(examples),
        evaluated_mean_logit_difference=namespace["total_logit_diff"] / evaluated,
        console=console,
    )


def audit(root):
    hashes = {}
    for name, expected in PINS.items():
        actual = hashlib.sha256((root / name).read_bytes()).hexdigest()
        assert actual == expected, (name, actual)
        hashes[name] = actual
    source = (root / "readingcomp_evaluation.py").read_text(encoding="utf-8")
    parsed = ast.parse(source)
    functions = {node.name: node for node in parsed.body if isinstance(node, ast.FunctionDef)}
    loader_namespace = dict(csv=csv)
    compile_slice([functions["load_examples"]], loader_namespace)
    load = loader_namespace["load_examples"]
    main = next(node for node in parsed.body if isinstance(node, ast.If))
    nodes = [node for node in main.body if 349 <= node.lineno <= 384]
    assert nodes[0].lineno == 349 and nodes[-1].lineno == 384
    # The last selected node is the entire original per-condition print loop.
    assert nodes[-1].end_lineno == 389
    tree = json.loads((root / "tree.json").read_text(encoding="utf-8"))
    assert tree["sha"] == "ffc36411eccfd98f216791a2b8dfe08177a9c194"
    assert tree["truncated"] is False
    defaults = [node for node in ast.walk(main) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument"
                and node.args and isinstance(node.args[0], ast.Constant)
                and node.args[0].value == "--dataset"]
    assert len(defaults) == 1
    default = next(x.value.value for x in defaults[0].keywords if x.arg == "default")
    default_present = default in {x["path"] for x in tree["tree"]}
    assert default == "data_csv/garden_path_samelen_readingcomp.csv"
    assert default_present is False
    datasets = []
    for name in list(PINS)[2:]:
        with (root / name).open(newline="", encoding="utf-8") as stream:
            rows = list(csv.reader(stream))[1:]
        tokenizer = TokenizerStub()
        examples = load(str(root / name), tokenizer)
        assert len(examples) == 2 * len(rows)
        for row, pair, calls in zip(rows, zip(examples[::2], examples[1::2]),
                                    zip(*(iter(tokenizer.calls),) * 5), strict=True):
            assert pair[0]["correct_answer"].values == (0,)
            assert pair[1]["correct_answer"].values == (1,)
            assert pair[0]["ambiguous"] == pair[1]["ambiguous"] == (row[1] == "True")
            assert calls == ((row[2], True), (" " + row[-2], False),
                             (" " + row[-1], False), (" No", False), (" Yes", False))
        assert load(str(root / name), TokenizerStub(multi_answer=True)) == []
        datasets.append(dict(path=name, source_rows=len(rows),
                             source_ambiguity_flags=dict(Counter(row[1] for row in rows)),
                             accounting=accounting(nodes, examples)))
    mixed, ambiguous = datasets
    assert mixed["accounting"]["loaded_questions"] == 288
    assert mixed["accounting"]["evaluated_questions"] == 144
    assert mixed["accounting"]["author_overall_accuracy"] == 0.5
    assert mixed["accounting"]["evaluated_accuracy"] == 1.0
    assert ambiguous["accounting"]["loaded_questions"] == 144
    assert ambiguous["accounting"]["evaluated_questions"] == 144
    assert ambiguous["accounting"]["author_overall_accuracy"] == 1.0

    eval_namespace = dict(torch=SimpleNamespace(no_grad=nullcontext))
    compile_slice([functions["eval_example"]], eval_namespace)
    evaluate = eval_namespace["eval_example"]
    indexed_positions = []

    class LogitsStub:
        def __init__(self, margin):
            self.margin = margin

        def __getitem__(self, index):
            batch, position, target = index
            assert batch == 0 and position == -1
            indexed_positions.append(position)
            return self.margin if target.values == (1,) else 0.0

    outcomes = []
    for margin in (-1.0, 0.0, 1.0):
        saved = SimpleNamespace(value=LogitsStub(margin))
        model = SimpleNamespace(trace=lambda prompt: nullcontext(),
                                embed_out=SimpleNamespace(output=SimpleNamespace(save=lambda: saved)))
        correct, difference = evaluate(model, "fixture prompt", TensorStub([1]), TensorStub([0]))
        assert correct == (margin > 0.0) and difference == margin
        outcomes.append(dict(logit_difference=margin, correct=correct))
    try:
        evaluate(SimpleNamespace(trace=lambda prompt: nullcontext(), lm_head=object()),
                 "fixture prompt", TensorStub([1]), TensorStub([0]))
    except AttributeError as error:
        assert "embed_out" in str(error)
    else:
        raise AssertionError("Missing embed_out should fail in the pinned source")
    return dict(
        source_commit="3ea8380a08e6ea601cf65f1b624f74ef29fc765b", source_hashes=hashes,
        default_dataset=default, default_present=default_present, datasets=datasets,
        strict_comparison=outcomes, all_synthetic_indexed_positions=indexed_positions,
        multi_token_answer_rows_rejected=True, lm_head_only_wrapper_rejected=True,
        tokenizer_call_contract_matched=True, exact_checkout_baseline_ready=False,
        model_inference=False, actual_tokenizer_qualified=False,
        executed_slices=["load_examples", "main lines 349-389", "eval_example (no interventions)"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.archive)
    result["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    encoded = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.output.exists():
        assert args.output.read_text(encoding="utf-8") == encoded, "Preserve earlier output"
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")


if __name__ == "__main__":
    main()
