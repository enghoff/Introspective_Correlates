"""Check prospective routing token layouts; never loads model weights."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from plan import render


def preflight(model_dir: Path) -> dict:
    # Keep tokenizer imports out of the pure material renderer.
    from transformers import AutoTokenizer

    ledger = render()
    tok = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True)
    rows = []
    for row in ledger["rows"]:
        ids = tok.encode(row["prefix"], add_special_tokens=False)
        if tok.decode(ids) != row["prefix"]:
            raise ValueError("prefix round trip failed")
        who = tok.encode(" who", add_special_tokens=False)
        if len(who) != 1 or ids[-1] != who[0]:
            raise ValueError("terminal who must be one stable token")
        target_ids = []
        for pair in ledger["targets"]:
            for target in pair:
                appended = tok.encode(row["prefix"] + target, add_special_tokens=False)
                if appended[:-1] != ids or len(appended) != len(ids) + 1:
                    raise ValueError("target does not append one token")
                if tok.decode([appended[-1]]) != target:
                    raise ValueError("target token round trip failed")
                target_ids.append(appended[-1])
        spans = {}
        encoding = tok(row["prefix"], add_special_tokens=False, return_offsets_mapping=True)
        for key in ("H", "L"):
            noun = row[key]
            offset = row["prefix"].index(noun)
            indices = [
                i for i, (start, end) in enumerate(encoding["offset_mapping"])
                if start < offset + len(noun) and end > offset
            ]
            if not indices or indices[-1] >= len(ids) - 1:
                raise ValueError("invalid noun span")
            spans[key] = {
                "char_start": offset, "char_end": offset + len(noun), "token_indices": indices,
                "tokens": tok.convert_ids_to_tokens([ids[i] for i in indices]),
            }
        rows.append({
            "row_id": row["id"], "input_ids": ids, "who_index": len(ids) - 1,
            "target_ids": target_ids, "noun_spans": spans,
        })
    return {
        "status": "tokenizer_only_no_neural_inference", "schema": "routing-tokenizer-preflight-v1",
        "material_sha256": ledger["material_sha256"], "vocabulary_size": len(tok),
        "tokenizer_class": type(tok).__name__, "rows": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    artifact = preflight(args.model_dir)
    raw = (json.dumps(artifact, indent=2) + "\n").encode("utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(json.dumps({
        "path": str(args.output.resolve()), "sha256": hashlib.sha256(raw).hexdigest(),
        "prefixes": len(artifact["rows"]),
        "input_tokens": sum(len(row["input_ids"]) for row in artifact["rows"]),
        "min_tokens": min(len(row["input_ids"]) for row in artifact["rows"]),
        "max_tokens": max(len(row["input_ids"]) for row in artifact["rows"]),
        "vocabulary_size": artifact["vocabulary_size"],
    }, indent=2))


if __name__ == "__main__":
    main()
