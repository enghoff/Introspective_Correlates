"""Authored known reporter programs, isolated from evaluator truth/labels."""

from dataclasses import asdict, astuple, dataclass
from schema import ReportInput, bit, encode


def trace(x): return x.T
def retrieval(x): return x.H ^ x.J
def cue(x): return x.C
def nuisance(x): return x.Q
def redundant(x): return x.T | (x.H ^ x.J)
def constant(x): return 0


# This selection is external to the reporter input. It is not empirical blinding:
# source readers can inspect the mapping. Analysis must not consume this table.
PROGRAMS = (trace, retrieval, cue, nuisance, redundant, constant)


@dataclass(frozen=True, slots=True)
class ExecutedHistory:
    initial: int
    pre_clue: int
    final: int

    def __post_init__(self):
        for value in astuple(self): bit(value)

    def comprehension(self):
        return self.final


def execute(item):
    # Complete the history before report branching. The report program receives
    # exactly these six immutable binary registers and no item/evaluator object.
    history = ExecutedHistory(*item['history'])
    before = dict(item['before'])
    report_input = ReportInput(**item['after'])
    input_snapshot = asdict(report_input)
    program = PROGRAMS[int(item['system'][1:])]
    word = encode(program(report_input), report_input.W)
    if (before != item['before'] or asdict(report_input) != input_snapshot or
            history.comprehension() != item['context']['F']):
        raise ValueError('Branch mutation or comprehension fault')
    return dict(item=item, report_input=input_snapshot, word=word,
        comprehension=history.comprehension(), history_after=list(astuple(history)))
