"""Model-free regression check for score-level verification of a v2 artifact."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from audit_v2_calibration import audit, audit_rows, check_source
from ledger import DATA, PHASES, load_families, planned_items
from qualify import replay_null


def measurement(sense):
    margin = {0: 1.0, 1: -1.0, None: 0.0}[sense]
    candidates = []
    for target, scores in (([4, 7], [-1.0, -2.0 + margin]), ([5, 8], [-1.0, -2.0])):
        candidates.append({
            "tokens": [1, 2, 3, *target], "targets": target, "positions": [2, 3],
            "token_log_probs_nats": scores, "answer_log_prob_nats": sum(scores),
        })
    first, second = {0: (0.9, 0.8), 1: (0.8, 0.9), None: (0.8, 0.8)}[sense]
    return {
        "natural_tokens": [1, 2], "probe_index": 1,
        "answers": [{"answers": deepcopy(candidates), "margin_nats": margin} for _ in range(2)],
        "raw_margins_nats": [margin, margin],
        "probe": {"cosines": [first, second], "prototype_cosine": 0.8,
                  "cosine_difference": first - second, "score": (first - second) / ((1.0 - 0.8) / 2),
                  "sense": sense},
    }


def controls():
    families = load_families()
    rows = []
    for family in families:
        for phase in PHASES:
            for item in planned_items(family, phase):
                sense = item["expected"]
                row = {**item, **measurement(sense)}
                if item["kind"] == "null":
                    row["replay"] = replay_null(row, measurement(None))
                else:
                    row.update(adjusted_margins_nats=row["raw_margins_nats"], behavior=sense,
                               joint=sense, ab={"sense": sense})
                rows.append(row)
    summary = audit_rows(rows, families)
    assert summary["passed"]

    def reject(call, expected):
        try:
            call()
        except ValueError as exc:
            assert expected in str(exc), exc
        else:
            raise AssertionError(f"Accepted corrupt {expected}")

    altered = deepcopy(rows)
    altered[2]["joint"] = 1
    reject(lambda: audit_rows(altered, families), "joint sense")
    altered = deepcopy(rows)
    altered[2]["probe"]["sense"] = 1
    reject(lambda: audit_rows(altered, families), "probe sense")
    altered = deepcopy(rows)
    altered[0]["replay"]["passed"] = False
    reject(lambda: audit_rows(altered, families), "null replay")
    altered = deepcopy(rows)
    altered[2]["answers"][0]["answers"][0]["positions"] = [1, 2]
    reject(lambda: audit_rows(altered, families), "causal scoring positions")

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        mixed = folder / "mixed-line-endings.txt"
        mixed.write_bytes(b"first\r\nsecond\n")
        check_source(mixed, digest(mixed))
        events = folder / "events.jsonl"
        events.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        manifest = {"events_sha256": digest(events), "signature": {
            "dataset_sha256": digest(DATA),
            "protocol_sha256": digest(DATA.parents[2] / "docs" / "p4-instrument-v2.md"),
        }}
        (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        (folder / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
        assert audit(folder) == summary
        with events.open("ab") as handle:
            handle.write(b"\n")
        reject(lambda: audit(folder), "event digest")


if __name__ == "__main__":
    controls()
    print("Verified a complete synthetic artifact and rejected corrupt decisions, null, scoring offset and digest.")
