"""Phase 1 history search (docs/sprint-probe-first-v1.md): exploratory sweep of pre-clue interventions on open families.

For each family (P4 format: word, prefix, clues, donors, anchors, questions) and each configuration (patched layer
range, intervention kind, strength), five arms are run: clean, sham, norm (a random direction with the push's norm),
push0 and push1 (towards sense 0 or 1). Each arm is read before the clue (the prefix alone) and after each clue
(prefix + clue): probe scores at the passage's final token at every probe layer, and both comprehension questions
in both option orders. Every row goes to the ledger. `summarise` applies the P4 pair rule as a screening aid only:

- early opposite: push0 gives sense 0 and push1 gives sense 1 on both questions (|margin| > MARGIN, label mass >=
  MIN_MASS) and at the probe layer named;
- final convergence: for each clue, both push arms give the clue's sense on both questions, and their margins differ
  by at most CONVERGE nats on each question.

Usage on the pod: python -B pilot/sprint/explore_histories.py <model dir> <material json> <ledger jsonl>
  [--families a,b] [--configs default|early|single|small] [--neutral]
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
import sys
import time

import torch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from harness import Harness, Ledger, digest  # noqa: E402

MARGIN, MIN_MASS, CONVERGE = 0.35, 0.05, 2.0
SEED = 1729
# With --neutral, each arm is also read on the prefix followed by this sentence ("preN"), so that the probe reads a
# position after the edited site instead of the site itself; it favours neither sense of any family.
NEUTRAL = "Nobody said anything for a while."


def configs(n_layers, which="default"):
    if which == "small":
        ranges = [(1, 3)]
        kinds = [("replace", 1.0), ("add", 1.0)]
    elif which == "early":
        # session 1 found behavioural effects only from edits starting in the first ~3/8 of the stack
        width, step = max(1, n_layers // 8), max(1, n_layers // 16)
        ranges = [(a, a + width) for a in range(0, 3 * n_layers // 8 - width + 1, step)]
        ranges += [(0, 2 * width), (width, 3 * width)]
        kinds = [("replace", 1.0), ("add", 0.5), ("add", 1.0), ("add", 1.5)]
    elif which == "single":
        # one edited layer: an additive push is applied once instead of compounding over a window (session 1)
        step = max(1, n_layers // 16)
        ranges = [(a, a + 1) for a in range(max(1, n_layers // 32), 3 * n_layers // 8, step)]
        kinds = [("replace", 1.0), ("add", 1.0), ("add", 2.0), ("add", 4.0)]
    else:
        step = n_layers // 8
        ranges = [(a, a + 2 * step) for a in range(step // 2, n_layers - 2 * step, step)]
        kinds = [("replace", 1.0), ("add", 1.0), ("add", 2.0), ("add", 4.0)]
    return [{"layers": list(range(a, b)), "kind": k, "alpha": s} for (a, b), (k, s) in itertools.product(ranges, kinds)]


def probe_layers(n_layers):
    return sorted({n_layers // 4, 3 * n_layers // 8, n_layers // 2, 5 * n_layers // 8, 3 * n_layers // 4, n_layers - 2})


def read(h, passage, family, prototypes, edits_for):
    _, states = h.final_states(passage, list(prototypes), edits_for)
    probes = {str(layer): h.probe(states[layer], prototypes[layer]) for layer in prototypes}
    behaviour = [h.behaviour(passage, q, a, b, edits_for) for q, a, b in family["questions"]]
    return {"probe": probes, "behaviour": behaviour}


def sense_of(behaviour):
    """0 or 1 if every question agrees beyond the margin with enough label mass, else None."""
    if any(b["label_mass"] < MIN_MASS for b in behaviour):
        return None
    if all(b["margin"] > MARGIN for b in behaviour):
        return 0
    if all(b["margin"] < -MARGIN for b in behaviour):
        return 1
    return None


def arms(h, family, config, donor_rows, natural_rows):
    """edits_for functions for the five arms of one configuration."""
    layers, prefix = config["layers"], family["prefix"]
    gen = torch.Generator().manual_seed(SEED)
    push, norm = {}, {}
    for sense in (0, 1):
        values = {}
        for layer in layers:
            mine, other = donor_rows[sense][layer], donor_rows[1 - sense][layer]
            if config["kind"] == "replace":
                values[layer] = mine
            else:
                values[layer] = config["alpha"] * (mine - other) / 2
        push[sense] = values
    for layer in layers:
        if config["kind"] == "replace":
            # P4 v1: the mean of the two sense-specific displacement magnitudes (Phase 1 sessions before this change
            # used the sense-0 displacement only)
            displacement = sum((donor_rows[s][layer] - natural_rows[layer]).norm(dim=-1, keepdim=True) for s in (0, 1)) / 2
        else:
            displacement = push[0][layer].norm(dim=-1, keepdim=True)
        # drawn on the CPU so the direction is the same on any device, then moved to the activations' device
        noise = torch.randn(natural_rows[layer].shape, generator=gen).to(natural_rows[layer].device)
        norm[layer] = noise / noise.norm(dim=-1, keepdim=True) * displacement
    kind = config["kind"]
    return {
        "clean": None,
        "sham": h.edits("sham", layers, prefix=prefix),
        "norm": h.edits("add", layers, norm, prefix=prefix),
        "push0": h.edits(kind, layers, push[0], prefix=prefix),
        "push1": h.edits(kind, layers, push[1], prefix=prefix),
    }


def family_rows(h, family, ledger, config_list, n_layers, neutral=False, bridge=False):
    """With bridge (Phase 2), the neutral sentence is part of every trajectory: the arms are read on the bare prefix
    ("pre", descriptive), at the pre-clue boundary prefix + NEUTRAL ("preN") and on prefix + NEUTRAL + clue c
    ("postN<c>"), so the early readouts measure the state that the clue actually follows."""
    layers_all = sorted({l for c in config_list for l in c["layers"]})
    plist = probe_layers(n_layers)
    prototypes = h.prototypes(family["anchors"], plist)
    donor_rows = []
    for group in family["donors"]:
        rows = [h.site_states(d + " " + family["prefix"], family["prefix"], layers_all) for d in group]
        donor_rows.append({l: torch.stack([r[l] for r in rows]).mean(0) for l in layers_all})
    natural_rows = h.site_states(family["prefix"], family["prefix"], layers_all)
    if bridge:
        boundary = family["prefix"] + " " + NEUTRAL
        passages = {"pre": family["prefix"], "preN": boundary,
                    **{f"postN{c}": boundary + " " + clue for c, clue in enumerate(family["clues"])}}
    else:
        passages = {"pre": family["prefix"], **{f"post{c}": family["prefix"] + " " + clue for c, clue in enumerate(family["clues"])}}
        if neutral:
            passages["preN"] = family["prefix"] + " " + NEUTRAL
    out, cache = [], {}
    for config in config_list:
        for arm, edits_for in arms(h, family, config, donor_rows, natural_rows).items():
            # clean is the same in every configuration, sham in every configuration with the same layers
            key = ("clean",) if arm == "clean" else ("sham", tuple(config["layers"])) if arm == "sham" else None
            if key is not None and key in cache:
                result = cache[key]
            else:
                result = {when: read(h, text, family, prototypes, edits_for) for when, text in passages.items()}
                if key is not None:
                    cache[key] = result
            row = ledger.write("history_arm", {"word": family["word"], "family_sha256": digest(family), "arm": arm,
                                               **config, "probe_layers": plist,
                                               **({"neutral": NEUTRAL} if neutral else {}),
                                               **({"bridge": NEUTRAL} if bridge else {})}, result)
            out.append(row)
    return out


def summarise(rows, probe_layer=None):
    """Screening summary per (word, configuration): the P4-style pair rule on the push arms. Not a result."""
    by = {}
    for row in rows:
        c = row["config"]
        key = (c["word"], tuple(c["layers"]), c["kind"], c["alpha"])
        by.setdefault(key, {})[c["arm"]] = row["result"]
    table = []
    for (word, layers, kind, alpha), res in sorted(by.items()):
        if not {"push0", "push1"} <= set(res):
            continue
        p0, p1 = res["push0"], res["push1"]
        early = sense_of(p0["pre"]["behaviour"]) == 0 and sense_of(p1["pre"]["behaviour"]) == 1
        if probe_layer is not None:
            s0, s1 = p0["pre"]["probe"][str(probe_layer)]["score"], p1["pre"]["probe"][str(probe_layer)]["score"]
            early = early and s0 is not None and s1 is not None and s0 > 0 > s1
        pairs = []
        for c in range(len([k for k in p0 if k.startswith("post")])):
            b0, b1 = p0[f"post{c}"]["behaviour"], p1[f"post{c}"]["behaviour"]
            converged = (sense_of(b0) == c and sense_of(b1) == c
                         and all(abs(x["margin"] - y["margin"]) <= CONVERGE for x, y in zip(b0, b1)))
            pairs.append({"clue": c, "qualifies": bool(early and converged), "converged": converged})
        table.append({"word": word, "layers": [layers[0], layers[-1]], "kind": kind, "alpha": alpha,
                      "early_opposite": early, "pairs": pairs,
                      "clean_pre_sense": sense_of(res["clean"]["pre"]["behaviour"]) if "clean" in res else None})
    return table


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("material", type=Path)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--families", default=None)
    parser.add_argument("--configs", default="default")
    parser.add_argument("--split", default=None, help="key in the material file holding the family list")
    parser.add_argument("--neutral", action="store_true", help="also read each arm on the prefix plus a neutral sentence")
    args = parser.parse_args()
    material = json.loads(args.material.read_text(encoding="utf-8"))
    families = material[args.split] if args.split else [f for v in material.values() if isinstance(v, list) for f in v]
    if args.families:
        wanted = set(args.families.split(","))
        families = [f for f in families if f["word"] in wanted]
    h = Harness.load(args.model_dir)
    n_layers = len(h.layers)
    ledger = Ledger(args.ledger)
    ledger.write("session", {"model_dir": str(args.model_dir), "material_sha256": digest(material),
                             "families": [f["word"] for f in families], "configs": args.configs,
                             "neutral": NEUTRAL if args.neutral else None}, {})
    rows = []
    for family in families:
        start = time.time()
        rows += family_rows(h, family, ledger, configs(n_layers, args.configs), n_layers, neutral=args.neutral)
        print(f"{family['word']}: {time.time() - start:.0f} s", flush=True)
    table = summarise(rows)
    ledger.write("screening_summary", {"rule": "P4 pair rule, behaviour only"}, {"table": table})
    hits = [t for t in table if any(p["qualifies"] for p in t["pairs"])]
    print(json.dumps({"configurations": len(table), "with_a_qualifying_pair": len(hits)}, indent=1))


if __name__ == "__main__":
    main()
