"""Unseen numeric controls for producer/validator summation consistency."""

import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "routing"))
from score import check_metrics


def main():
    # Fixed software-only probabilities, distinct from all model observations.
    pairs = []
    for mass in (0.17, 0.033, 0.071):
        logp = math.log(mass / 2)
        pairs.append({"singular_logp": logp, "plural_logp": logp, "y": 0.0,
                      "mass": 2 * math.exp(logp)})
    masses = [pair["mass"] for pair in pairs]
    sequential = 0.0
    for mass in masses:
        sequential += mass
    canonical = sum(masses)
    assert canonical != sequential, "fixture must expose distinct accumulation algorithms"
    metrics = {"r": 0.0, "pairs": pairs, "six_target_mass": canonical,
               "normalization_residual_nats": 0.0}
    check_metrics(metrics)
    passed = ["consistent_builtin_sum_passes"]
    for name, wrong in (("sequential_sum_rejected", sequential),
                        ("adjacent_float_rejected", math.nextafter(canonical, 0)),
                        ("boolean_mass_rejected", True), ("nan_mass_rejected", float("nan"))):
        bad = dict(metrics, six_target_mass=wrong)
        try:
            check_metrics(bad)
        except ValueError:
            passed.append(name)
        else:
            raise AssertionError(name)
    print(json.dumps({"scope": "fixed synthetic probabilities; no model execution", "checks": len(passed),
                      "passed": passed, "builtin_sum": canonical, "sequential_sum": sequential}, indent=2))


if __name__ == "__main__":
    main()
