"""Actual study-scoped guard boundaries with mocked native measurements/time."""

import json
from pathlib import Path
import sys
from unittest.mock import patch

PILOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PILOT/"mapped"),str(PILOT)]
import mapped_resources as study
import resources as legacy


def main():
    passed = []
    gib = 1024**3
    cap=int(2.5*gib)
    cases = (("within",10*gib,gib,gib,100.,False),
             ("exact_free_floor",4*gib,gib,gib,100.,False),
             ("below_free_floor",4*gib-1,gib,gib,100.,True),
             ("exact_working_cap",10*gib,cap,gib,100.,True),
             ("exact_private_cap",10*gib,gib,cap,100.,True),
             ("before_engineering_cap",10*gib,gib,gib,119.9,False),
             ("exact_engineering_cap",10*gib,gib,gib,120.,True))
    for name,free,rss,private,elapsed,reject in cases:
        guard = study.MappedGuard.__new__(study.MappedGuard)
        guard.started = 0.
        guard.minimum_free = None
        guard.maximum_rss = guard.maximum_private = 0
        guard.measure = lambda:(free,rss,private)
        caught = False
        with patch.object(study.time,"monotonic",lambda:elapsed):
            try:
                guard.check()
            except RuntimeError:
                caught = True
        assert caught == reject,name
        assert guard.read() == {"minimum_windows_free_bytes":free,"maximum_working_set_bytes":rss,"maximum_private_bytes":private}
        passed.append(name)
    assert legacy.MAX_SECONDS == 840
    passed.append("historical_guard_unchanged")
    print(json.dumps({"status":"software_guard_boundaries_only_no_native_measurement_or_model", "count":len(passed),"passed":passed},indent=2))


if __name__ == "__main__":
    main()
