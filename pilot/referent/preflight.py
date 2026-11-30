"""Tokenizer-only actual material alignment; never imports or loads model weights."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from plan import render


def preflight(model_dir: Path) -> dict:
    from transformers import AutoTokenizer

    ledger = render()
    tok = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True, trust_remote_code=False)
    waited = tok.encode(" waited", add_special_tokens=False)
    targets = [tok.encode(t, add_special_tokens=False) for t in ledger["targets"]]
    if len(waited) != 1 or any(len(t) != 1 for t in targets) or targets[0] == targets[1]:
        raise ValueError("unstable boundary or targets")
    layouts = {}
    for r in ledger["rows"]:
        prefix = r["prefix"]
        encoded = tok(prefix, add_special_tokens=False, return_offsets_mapping=True)
        ids = encoded["input_ids"]
        if tok.decode(ids) != prefix or ids[-1] != waited[0]:
            raise ValueError("prefix boundary round trip")
        spans = {}
        for key in ("first_name", "second_name", "subject"):
            start = prefix.rindex(r[key]) if key == "subject" else prefix.index(r[key])
            end = start + len(r[key])
            indices = [i for i, (a, b) in enumerate(encoded["offset_mapping"]) if a < end and b > start]
            if len(indices) != 1:
                raise ValueError(f"name/subject is not one aligned token: {r['id']} {key}")
            spans[key] = {"start": start, "end": end, "indices": indices}
        branches = []
        for suffix in ledger["suffixes"]:
            text = prefix + suffix
            branch_ids = tok.encode(text, add_special_tokens=False)
            if branch_ids[:len(ids)] != ids or tok.decode(branch_ids) != text:
                raise ValueError("diagnostic alters prefix IDs")
            for target, target_id in zip(ledger["targets"], targets):
                appended = tok.encode(text + target, add_special_tokens=False)
                if appended != branch_ids + target_id or tok.decode(target_id) != target:
                    raise ValueError("target is not exactly one next token")
            branches.append({"input_ids": branch_ids, "score_index": len(branch_ids)-1})
        layouts[r["id"]] = {"input_ids": ids, "boundary_index": len(ids)-1,
                             "wrong_index": spans["first_name"]["indices"][-1],
                             "spans": spans, "branches": branches}
    lengths = {len(r["input_ids"]) for r in layouts.values()}
    if len(lengths) != 1:
        raise ValueError("host/source absolute boundary positions differ")
    for c in ledger["calls"]:
        if c["source_id"] is not None:
            host, source = layouts[c["row_id"]], layouts[c["source_id"]]
            if host["boundary_index"] != source["boundary_index"]:
                raise ValueError("misaligned transplant")
    call_lengths = [len(layouts[c["row_id"]]["input_ids"] if c["suffix"] is None else
                        layouts[c["row_id"]]["branches"][c["suffix"]]["input_ids"]) for c in ledger["calls"]]
    config = json.loads((model_dir / "config.json").read_text(encoding="utf-8"))
    if config["num_hidden_layers"] != 28 or config["hidden_size"] != 1536:
        raise ValueError("unexpected architecture config")
    return {"schema": "referent-payload-tokenizer-preflight-v1", "status": "tokenizer_only_no_neural_inference",
            "material_sha256": ledger["material_sha256"], "tokenizer_class": type(tok).__name__,
            "tokenizer_size": len(tok), "configured_output_width": config["vocab_size"],
            "target_ids": [t[0] for t in targets], "waited_id": waited[0], "layouts": layouts,
            "summary": {"prefixes": len(layouts), "max_calls": len(call_lengths),
                        "prefix_tokens": sorted(lengths), "call_input_tokens": sum(call_lengths),
                        "min_call_tokens": min(call_lengths), "max_call_tokens": max(call_lengths),
                        "projection_bytes": len(call_lengths)*config["vocab_size"]*2,
                        "linear_planning_seconds_at_10_token_reference": 203.907/580*sum(call_lengths)/10,
                        "planning_caveat": "Linear length scaling is an unmeasured comparator, not a throughput bound."}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = preflight(args.model_dir)
    raw = (json.dumps(result, indent=2) + "\n").encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(json.dumps({"path": str(args.output.resolve()), "sha256": hashlib.sha256(raw).hexdigest(),
                      "material_sha256": result["material_sha256"], "summary": result["summary"],
                      "target_ids": result["target_ids"], "waited_id": result["waited_id"]}, indent=2))


if __name__ == "__main__":
    main()
