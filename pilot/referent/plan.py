"""Prospective referent/payload material and finite ledger; no model imports."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path

MATERIAL = Path(__file__).with_name("material-v1.json")
TEMPLATE = "It happened like this: {first_name} had a {first_color} badge. {second_name} had a {second_color} badge. {subject} waited"
SUFFIXES = (". His badge was", ". The person who waited had a badge that was")
BITS = (0, 1)


def render(material_path: Path = MATERIAL) -> dict:
    raw = material_path.read_bytes()
    material = json.loads(raw)
    if (material["schema"] != "referent-payload-material-v1" or material["prefix_template"] != TEMPLATE
            or material["suffixes"] != list(SUFFIXES) or material["targets"] != [" red", " blue"]):
        raise ValueError("material specification differs")
    groups = material["groups"]
    if Counter(g["partition"] for g in groups) != {"fit": 4, "calibration": 4, "evaluation": 4}:
        raise ValueError("wrong partitions")
    names = [n for g in groups for k in ("entities", "mismatch") for n in g[k]]
    if (len(names) != 48 or len(set(names)) != 48 or any(not n.isalpha() for n in names)
            or len({g["id"] for g in groups}) != 12):
        raise ValueError("identity overlap or bad group")
    rows, calls, cells = [], [], []

    def row(g, kind, order, assignment, referent=None):
        identity_names = g["mismatch"] if kind == "mismatch" else g["entities"]
        first, second = identity_names[order], identity_names[1 - order]
        colors = ["red" if i == assignment else "blue" for i in BITS]
        subject = "He" if referent is None else identity_names[referent]
        key = f"{g['id']}:{kind}:o{order}:h{assignment}" + ("" if referent is None else f":i{referent}")
        result = {
            "id": key, "group": g["id"], "partition": g["partition"], "kind": kind,
            "order": order, "assignment": assignment, "referent": referent,
            "first_name": first, "second_name": second, "subject": subject,
            "class": None if referent is None else referent ^ order,
            "color_index": None if referent is None else int(referent != assignment),
            "prefix": TEMPLATE.format(first_name=first, second_name=second,
                                      first_color=colors[order], second_color=colors[1-order], subject=subject),
        }
        rows.append(result)
        return key

    def call(row_id, phase, arm="clean", suffix=None, source=None, cell=None):
        key = f"{row_id}:{phase}:{arm}"
        if cell is not None:
            key += f":od{cell['donor_order']}:d{cell['donor_assignment']}:i{cell['referent']}"
        if suffix is not None:
            key += f":s{suffix}"
        result = {"id": key, "row_id": row_id, "phase": phase, "arm": arm,
                  "suffix": suffix, "source_id": source, "cell_id": None if cell is None else cell["id"],
                  "repeat_of": None}
        calls.append(result)
        return result

    for partition in ("fit", "calibration"):
        part_rows = []
        for g in groups:
            if g["partition"] == partition:
                for o, h, i in product(BITS, repeat=3):
                    part_rows.append(row(g, "clear", o, h, i))
        for key in part_rows:
            call(key, f"{partition}_prefix")
        if partition == "calibration":
            for key in part_rows:
                for s in BITS:
                    call(key, "calibration_diagnostic", suffix=s)

    eval_groups = [g for g in groups if g["partition"] == "evaluation"]
    for g in eval_groups:
        for o, h in product(BITS, repeat=2):
            row(g, "host", o, h)
        for kind in ("donor", "mismatch"):
            for o, d, i in product(BITS, repeat=3):
                row(g, kind, o, d, i)
    for r in rows:
        if r["partition"] == "evaluation":
            call(r["id"], "evaluation_prefix")
    for g in eval_groups:
        for oh, h, od, d, i in product(BITS, repeat=5):
            host = f"{g['id']}:host:o{oh}:h{h}"
            source = f"{g['id']}:donor:o{od}:h{d}:i{i}"
            cell = {
                "id": f"{host}:od{od}:d{d}:i{i}", "group": g["id"], "host_id": host,
                "source_id": source, "host_order": oh, "host_assignment": h,
                "donor_order": od, "donor_assignment": d, "referent": i,
                "expected_class": i ^ oh, "host_color_index": int(i != h),
                "donor_color_index": int(i != d), "disagreement": h != d,
            }
            cells.append(cell)
            for s in BITS:
                call(host, "evaluation_diagnostic", "main", s, source, cell)
    for arm in ("clean", "sham"):
        for r in rows:
            if r["kind"] == "host":
                for s in BITS:
                    call(r["id"], "evaluation_diagnostic", arm, s,
                         r["id"] if arm == "sham" else None)
    for arm in ("wrong", "mismatch"):
        for c in cells:
            if c["disagreement"]:
                source = c["source_id"] if arm == "wrong" else c["source_id"].replace(":donor:", ":mismatch:")
                for s in BITS:
                    call(c["host_id"], "evaluation_diagnostic", arm, s, source, c)
    for g in (eval_groups[0], eval_groups[-1]):
        for arm in ("clean", "main"):
            original = next(c for c in calls if c["id"].startswith(f"{g['id']}:host:o0:h0:")
                            and c["arm"] == arm and c["suffix"] == 0)
            calls.append({**original, "id": f"repeat:{len(calls)-784}:{original['id']}",
                          "repeat_of": original["id"], "phase": "repeat"})
    row_ids = {r["id"] for r in rows}
    if (len(rows) != 144 or len(row_ids) != 144 or len(calls) != 788
            or len({c["id"] for c in calls}) != 788 or len(cells) != 128
            or sum(c["disagreement"] for c in cells) != 64):
        raise ValueError("finite ledger mismatch")
    for c in calls:
        if c["row_id"] not in row_ids or c["source_id"] is not None and c["source_id"] not in row_ids:
            raise ValueError("unresolved source")
    baselines = {}
    for name, predict in {
        "fixed_red": lambda c: 0,
        "fixed_blue": lambda c: 1,
        "host_first": lambda c: int(c["host_order"] != c["host_assignment"]),
        "host_second": lambda c: int((1-c["host_order"]) != c["host_assignment"]),
        "donor_payload": lambda c: c["donor_color_index"],
        "source_ordinal_as_host_ordinal": lambda c: int((c["referent"] ^ c["donor_order"] ^ c["host_order"]) != c["host_assignment"]),
        "ideal_host_selector": lambda c: c["host_color_index"],
    }.items():
        baselines[name] = {}
        for stratum in ("all", "disagreement", "matching"):
            selected = [c for c in cells if stratum == "all" or c["disagreement"] == (stratum == "disagreement")]
            baselines[name][stratum] = {"correct": sum(predict(c) == c["host_color_index"] for c in selected),
                                         "total": len(selected)}
    return {"schema": "referent-payload-rendered-v1", "status": "unfrozen_no_neural_outputs",
            "material_sha256": hashlib.sha256(raw).hexdigest(), "targets": material["targets"],
            "suffixes": material["suffixes"], "groups": groups,
            "rows": rows, "cells": cells, "calls": calls, "logical_baselines": baselines}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ledger = render()
    data = (json.dumps(ledger, indent=2) + "\n").encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(data)
    print(json.dumps({"path": str(args.output.resolve()), "sha256": hashlib.sha256(data).hexdigest(),
                      "material_sha256": ledger["material_sha256"], "prefixes": len(ledger["rows"]),
                      "calls": len(ledger["calls"]), "phase_counts": dict(Counter(c["phase"] for c in ledger["calls"])),
                      "logical_baselines": ledger["logical_baselines"]}, indent=2))


if __name__ == "__main__":
    main()
