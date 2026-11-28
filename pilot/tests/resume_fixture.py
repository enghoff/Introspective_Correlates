"""Verify ledger continuation without loading model weights."""

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from run import append_event, completed_pairs, histories


class FixtureReader:
    def __init__(self):
        self.passages = []

    def tokens(self, passage):
        return ([10, 20, 30] if passage == "Story." else [10, 20, 30, 40]), None

    def prototypes(self, anchors):
        return None

    def boundary(self, passage, questions, prototypes, patch, clue_id=None):
        self.passages.append(passage)
        return {"sense": None}, None


if __name__ == "__main__":
    dev = [{"word": "fixture", "prefix": "Story.", "anchors": [], "questions": [],
            "clues": ["First clue.", "Second clue."]}]
    with TemporaryDirectory() as directory:
        ledger = Path(directory) / "events.jsonl"
        append_event(ledger, {"type": "history", "family": "fixture", "correct": 0})
        original = ledger.read_bytes()
        ledger.with_suffix(".pending").write_bytes(b'{"partial":')
        before = completed_pairs(ledger, dev)
        assert before == {("fixture", 0)}
        reader = FixtureReader()
        with patch("run.treatments", return_value={"sham": SimpleNamespace(positions=(1, 2))}):
            histories(reader, dev, ledger, before)
        assert reader.passages == ["Story.", "Story. Second clue."]
        assert ledger.read_bytes().startswith(original)
        assert completed_pairs(ledger, dev) == {("fixture", 0), ("fixture", 1)}
        append_event(ledger, {"type": "history", "family": "fixture", "correct": 1})
        try:
            completed_pairs(ledger, dev)
        except ValueError as error:
            assert "planned order" in str(error)
        else:
            raise AssertionError("Duplicate history pair was accepted")
    print("History resumption preserved a committed row, ignored an interrupted write, and rejected duplicates.")
