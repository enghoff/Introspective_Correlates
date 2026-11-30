"""Actual headroom sampling logic with fake clock/native memory, no real wait."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location("mapped_headroom",ROOT/"pilot/reference/check_mapped_headroom.py")
w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)


def main():
    passed=[]
    for case in ("ready","exact_floor","single_low_sample","slow_gap"):
        with tempfile.TemporaryDirectory(prefix="mapped-window-") as scratch:
            path=Path(scratch)/"window.json";clock=[0.];calls=[0]
            def measure():
                i=calls[0];calls[0]+=1
                free=w.THRESHOLD if case=="exact_floor" else 7*1024**3
                if case=="single_low_sample" and i==30:free=w.THRESHOLD-1
                return free,0,0
            def sleep(seconds):clock[0]+=1. if case=="slow_gap" else seconds
            with patch.object(w,"ResourceGuard",lambda:SimpleNamespace(measure=measure)), \
                 patch.object(w.time,"monotonic",lambda:clock[0]),patch.object(w.time,"sleep",sleep), \
                 contextlib.redirect_stdout(io.StringIO()):
                code=w.check(path)
            result=json.loads(path.read_bytes())
            assert calls[0]==61 and len(result["samples"])==61
            assert result["threshold_bytes"]==6*1024**3
            assert result["ready"] is (case in ("ready","exact_floor"))
            assert code==(0 if result["ready"] else 78)
            if case=="slow_gap":assert result["complete_window"] is False
            else:assert result["samples"][-1]["elapsed_seconds"]==30
            passed.append(case)
            try:w.check(path)
            except ValueError:pass
            else:raise AssertionError("existing window overwritten")
    passed.append("existing_window_preserved")
    print(json.dumps({"scope":"fake native readings and clock; no real readiness window","count":len(passed),"passed":passed},indent=2))


if __name__=="__main__":main()
