"""Phase 1 readout calibration (docs/sprint-probe-first-v1.md, "Readouts, calibrated first"): exploratory, every row kept.

Before any history search, check that the two readouts separate clear senses on passages they were not built from.
- Probe (Harness.probe, prototypes from anchors, read at the passage's final token; for the bare prefix that is the
  period right after the word). Tests per family and layer, with the sense the passage supports as the label:
  * anchor_cv: prototypes from one anchor per sense, tested on the other anchor of each sense (2 folds, 4 tests);
  * clue: prototypes from all anchors, tested on prefix + clue (2 tests): the final-reading condition;
  * donor: prototypes from all anchors, tested on donor context + prefix (4 tests): the naturally biased early state.
  The bare prefix's score is recorded without a label.
- Baselines on the same tests: mixed prototypes (each group holds one anchor of each sense; chance 50%), other-family
  prototypes (the next family's anchors, label by sense index; chance 50%, a selectivity check), and a bag-of-context
  probe on the mean input embedding of the passage text alone (the same prototype rule; lexical overlap only).
- Behaviour (Harness.behaviour, both option orders): every question on every anchor, clue and donor passage, with the
  margin's sign against the label and the label mass.
Accuracy here is the share of tests whose score sign matches the label (chance 50%; a zero or missing score counts as
wrong). No threshold is applied: thresholds for selection are fixed in the Phase 2 addendum.
Usage on the pod: python -B pilot/sprint/calibrate_readouts.py <model dir> <material json> <ledger jsonl> [--split key]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import torch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from harness import Harness, Ledger, digest, unit  # noqa: E402


def layers_for(n_layers):
    return sorted(set(range(n_layers // 8, n_layers, max(1, n_layers // 16))) | {n_layers - 1})


def prototypes_from(states_by_sense, layers):
    return {l: tuple(unit(torch.stack([unit(s[l]) for s in group]).mean(0)) for group in states_by_sense) for l in layers}


def correct(score, label):
    return score is not None and ((score > 0) if label == 0 else (score < 0))


class Calibration:
    def __init__(self, h: Harness, layers):
        self.h, self.layers = h, layers
        self.cache = {}

    def states(self, passage):
        if passage not in self.cache:
            self.cache[passage] = self.h.final_states(passage, self.layers)[1]
        return self.cache[passage]

    def bag(self, passage):
        ids = torch.tensor([self.h.ids(passage)], device=self.h.device)
        with torch.inference_mode():
            return {0: self.h.model.model.embed_tokens(ids)[0].float().mean(0).cpu()}

    def tests(self, family):
        p, (a0, a1), (d0, d1) = family["prefix"], family["anchors"], family["donors"]
        out = [("clue", p + " " + c, s) for s, c in enumerate(family["clues"])]
        out += [("donor", d + " " + p, s) for s, group in enumerate((d0, d1)) for d in group]
        return out

    def probe_rows(self, family, other):
        a0, a1 = family["anchors"]
        L = self.layers
        full = prototypes_from([[self.states(x) for x in a0], [self.states(x) for x in a1]], L)
        mixed = prototypes_from([[self.states(a0[0]), self.states(a1[1])], [self.states(a0[1]), self.states(a1[0])]], L)
        foreign = prototypes_from([[self.states(x) for x in other["anchors"][0]],
                                   [self.states(x) for x in other["anchors"][1]]], L)
        bag_full = prototypes_from([[self.bag(x) for x in a0], [self.bag(x) for x in a1]], [0])
        rows = []
        for k in range(2):  # anchor cross-validation: build from anchor k of each sense, test the other
            fold = prototypes_from([[self.states(a0[k])], [self.states(a1[k])]], L)
            bag_fold = prototypes_from([[self.bag(a0[k])], [self.bag(a1[k])]], [0])
            for s, test in ((0, a0[1 - k]), (1, a1[1 - k])):
                rows.append(self.row("anchor_cv", test, s, {"probe": fold}, bag_fold))
        for kind, passage, s in self.tests(family):
            rows.append(self.row(kind, passage, s, {"probe": full, "mixed": mixed, "foreign": foreign}, bag_full))
        prefix = {str(l): self.h.probe(self.states(family["prefix"])[l], full[l])["score"] for l in L}
        return rows, prefix

    def row(self, kind, passage, label, protos, bag_protos):
        st = self.states(passage)
        scores = {name: {str(l): self.h.probe(st[l], pr[l])["score"] for l in self.layers} for name, pr in protos.items()}
        scores["bag"] = self.h.probe(self.bag(passage)[0], bag_protos[0])["score"]
        return {"test": kind, "passage": passage, "label": label, "scores": scores}

    def behaviour_rows(self, family):
        rows = []
        passages = [("anchor", x, s) for s, group in enumerate(family["anchors"]) for x in group] + self.tests(family)
        for kind, passage, s in passages:
            for q, (question, first, second) in enumerate(family["questions"]):
                b = self.h.behaviour(passage, question, first, second)
                rows.append({"test": kind, "passage": passage, "label": s, "question": q, **b,
                             "correct": correct(b["margin"], s)})
        return rows


def summarise(families):
    """Accuracy (share of sign matches; chance 50%) per test kind, readout and layer, pooled over families."""
    acc = {}
    for fam in families:
        for r in fam["probe"]:
            for name, by in r["scores"].items():
                items = {"bag": by}.items() if name == "bag" else by.items()
                for layer, score in items:
                    key = (r["test"], name, layer)
                    acc.setdefault(key, []).append(correct(score, r["label"]))
    probe = {f"{t}|{n}|{l}": {"correct": sum(v), "n": len(v)} for (t, n, l), v in sorted(acc.items())}
    beh = {}
    for fam in families:
        for r in fam["behaviour"]:
            key = f"{r['test']}|q{r['question']}"
            entry = beh.setdefault(key, {"correct": 0, "n": 0, "low_mass": 0})
            entry["correct"] += r["correct"]
            entry["n"] += 1
            entry["low_mass"] += r["label_mass"] < 0.05
    return {"probe_accuracy": probe, "behaviour_accuracy": beh, "chance": 0.5}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("material", type=Path)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--split", default=None)
    args = parser.parse_args()
    material = json.loads(args.material.read_text(encoding="utf-8"))
    families = material[args.split] if args.split else [f for v in material.values() if isinstance(v, list) for f in v]
    h = Harness.load(args.model_dir)
    cal = Calibration(h, layers_for(len(h.layers)))
    ledger = Ledger(args.ledger)
    ledger.write("session", {"script": "calibrate_readouts", "material_sha256": digest(material),
                             "families": [f["word"] for f in families], "layers": cal.layers}, {})
    results = []
    for i, family in enumerate(families):
        other = families[(i + 1) % len(families)]
        probe, prefix = cal.probe_rows(family, other)
        result = {"word": family["word"], "foreign_word": other["word"], "probe": probe, "prefix_scores": prefix,
                  "behaviour": cal.behaviour_rows(family)}
        ledger.write("calibration_family", {"word": family["word"], "family_sha256": digest(family)}, result)
        results.append(result)
        print(family["word"], flush=True)
    summary = summarise(results)
    ledger.write("calibration_summary", {}, summary)
    print(json.dumps(summary["behaviour_accuracy"], indent=1))


if __name__ == "__main__":
    main()
