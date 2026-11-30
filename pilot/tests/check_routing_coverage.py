"""Low-mass and stratum counterexamples for the routing calibration gate."""

from copy import deepcopy
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "routing"))
from check_score import positive
from plan import render
from score import calibration, compare, coverage


def main():
    ledger = render()
    rows = ledger["rows"]
    original = positive(ledger)
    group = [row for row in rows if row["group"] == "brother-pilot" and row["context"] == "ambiguous"]
    low_mass = deepcopy(original)
    for row in group:
        for arm in ("a_plus", "a_minus"):
            record = low_mass[row["id"] + ":" + arm]
            for pair in record["pairs"]:
                pair["singular_logp"] -= 10
                pair["plural_logp"] -= 10
                pair["y"] = pair["plural_logp"] - pair["singular_logp"]
                pair["mass"] = math.exp(pair["singular_logp"]) + math.exp(pair["plural_logp"])
            record["six_target_mass"] = sum(pair["mass"] for pair in record["pairs"])
    result = compare(group, low_mass, "a_plus", "a_minus")
    assert all(pair["shape_passes"] for pair in result["pairs"])
    assert not result["coverage"] and not result["passes"]
    assert not coverage(low_mass[group[0]["id"] + ":a_plus"])
    passed = ["low_mass_does_not_qualify_despite_correct_switch_shape"]
    cal = [row for row in rows if row["partition"] == "calibration"]
    groups = list(dict.fromkeys(row["group"] for row in cal))
    cases = {
        "cell": [row for row in cal if row["cell"] == "SS"][:4],
        "label": [next(row for row in cal if row["group"] == group and row["context"] == "higher_only" and row["cell"] == cell) for group, cell in zip(groups, ("SS", "SP", "PS", "PP"), strict=True)],
        "group": [row for row in cal if row["group"] == groups[0] and (row["context"], row["cell"]) in (("higher_only", "SS"), ("higher_only", "SP"), ("lower_only", "PS"), ("lower_only", "PP"))],
    }
    for name, failed in cases.items():
        altered = deepcopy(original)
        for row in failed:
            altered[row["id"] + ":clean"]["r"] = 0.0
        result = calibration(rows, altered)
        assert result["successes"] == 28 and not result["passes"]
        required = {"cell": "by_cell", "label": "by_label", "group": "by_group"}[name]
        limits = {"by_cell": 6, "by_label": 14, "by_group": 6}
        assert min(result[required].values()) < limits[required]
        assert all(min(result[key].values()) >= limit for key, limit in limits.items() if key != required)
        passed.append(name + "_failure_blocks_despite_28_of_32_total")
    print(json.dumps({"status": "software_counterexamples_only_no_model_inference", "checks": len(passed), "passed": passed}, indent=2))


if __name__ == "__main__":
    main()
