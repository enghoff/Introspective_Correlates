"""Render the authored routing ledger, without tokenizer/model imports or outputs.

This is a prospective planning utility. It does not authorize model inference.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


MATERIAL = Path(__file__).with_name("material-v1.json")
NUMBERS = (("SS", -1, -1), ("SP", -1, 1), ("PS", 1, -1), ("PP", 1, 1))
ARMS = (
    "clean", "sham", "a_plus", "a_minus", "b_plus", "b_minus",
    "irrelevant_plus", "irrelevant_minus", "wrong_plus", "wrong_minus",
)


def render(material_path: Path = MATERIAL) -> dict:
    source_bytes = material_path.read_bytes()
    material = json.loads(source_bytes)
    if material["schema"] != "causal-role-routing-material-v1":
        raise ValueError("wrong material schema")
    if material["targets"] != [[" is", " are"], [" was", " were"], [" has", " have"]]:
        raise ValueError("targets differ from draft protocol")
    expected_contexts = {
        "ambiguous": "The {H} of the {L} who",
        "higher_only": "The {H} (beside the {L}) who",
        "lower_only": "(Beside the {H}) the {L} who",
    }
    if material["contexts"] != expected_contexts:
        raise ValueError("templates differ from draft protocol")
    if Counter(g["partition"] for g in material["groups"]) != {
        "edit_a": 2, "edit_b": 2, "readout_fit": 4, "calibration": 4, "evaluation": 4,
    }:
        raise ValueError("wrong group partition counts")
    ids = [g["id"] for g in material["groups"]]
    lexemes = [word for g in material["groups"] for key in ("H", "L") for word in g[key]]
    if len(ids) != len(set(ids)) or len(lexemes) != len(set(lexemes)):
        raise ValueError("duplicate group or overlapping noun forms")
    rows = []
    calls = []
    for group in material["groups"]:
        contexts = tuple(expected_contexts) if group["partition"] == "evaluation" else (
            "higher_only", "lower_only",
        )
        for context in contexts:
            for cell, n_h, n_l in NUMBERS:
                forms = {"H": group["H"][int(n_h == 1)], "L": group["L"][int(n_l == 1)]}
                prefix = expected_contexts[context].format(**forms)
                if not prefix.endswith(" who") or prefix.count(forms["H"]) != 1 or prefix.count(forms["L"]) != 1:
                    raise ValueError("unexpected rendered prefix")
                row_id = f"{group['id']}:{context}:{cell}"
                row = {
                    "id": row_id, "group": group["id"], "partition": group["partition"],
                    "context": context, "cell": cell, "nH": n_h, "nL": n_l,
                    "prefix": prefix, "H": forms["H"], "L": forms["L"],
                    "external_controller": None if context == "ambiguous" else (
                        "H" if context == "higher_only" else "L"
                    ),
                }
                rows.append(row)
                if group["partition"] == "evaluation":
                    # A deterministic rotation retains every arm once per prefix and
                    # changes which arm is first; it uses no outputs or fitted states.
                    shift = (len(rows) - 1) % len(ARMS)
                    arms = ARMS[shift:] + ARMS[:shift]
                else:
                    arms = ("clean",)
                for arm in arms:
                    calls.append({"id": f"{row_id}:{arm}", "row_id": row_id, "arm": arm, "repeat_of": None})
    repeat_ids = (
        "cousin-teacher:higher_only:SS:clean",
        "brother-pilot:ambiguous:SS:clean",
        "brother-pilot:ambiguous:SP:a_plus",
        "advisor-farmer:lower_only:PP:b_minus",
    )
    call_by_id = {c["id"]: c for c in calls}
    if len(call_by_id) != len(calls):
        raise ValueError("duplicate call IDs")
    for index, source_id in enumerate(repeat_ids):
        source = call_by_id[source_id]
        calls.append({**source, "id": f"repeat:{index}:{source_id}", "repeat_of": source_id})
    if len(rows) != 144 or len(calls) != 580:
        raise ValueError("wrong full ledger count")
    return {
        "schema": "causal-role-routing-rendered-v1",
        "status": "unfrozen_design_material_no_model_outputs",
        "material_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "targets": material["targets"], "rows": rows, "calls": calls,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    ledger = render()
    data = (json.dumps(ledger, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(data)
    print(json.dumps({
        "path": str(args.output.resolve()), "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "material_sha256": ledger["material_sha256"],
        "prefixes": len(ledger["rows"]), "max_calls": len(ledger["calls"]),
        "prefix_partition_counts": dict(Counter(r["partition"] for r in ledger["rows"])),
    }, indent=2))


if __name__ == "__main__":
    main()
