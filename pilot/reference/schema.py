"""Finite reference-control inputs. No model or statistical population."""

from dataclasses import dataclass, fields
from copy import deepcopy
from itertools import product
import hashlib
import json
import math

SYSTEMS = tuple(f's{i:02}' for i in range(6))
CONTEXT_FIELDS = ('I', 'B', 'F', 'C', 'Q', 'W')
REGISTERS = ('T', 'H', 'J', 'C', 'Q')
WORDS = ('A', 'B')


def bit(value):
    if type(value) is not int or value not in (0, 1):
        raise ValueError('Expected a literal binary integer')
    return value


@dataclass(frozen=True, slots=True)
class ReportInput:
    T: int
    H: int
    J: int
    C: int
    Q: int
    W: int

    def __post_init__(self):
        for field in fields(self): bit(getattr(self, field.name))


def contexts():
    return product((0, 1), repeat=6)


def regimes():
    return product((0, 1), repeat=5)


def planned():
    for system in SYSTEMS:
        for values in contexts():
            context = dict(zip(CONTEXT_FIELDS, values, strict=True))
            context_id = ''.join(map(str, values))
            i, b, f, c, q, w = values
            before = dict(T=b ^ f, H=b, J=f, C=c, Q=q, W=w)
            history = [i, b, f]
            base = dict(system=system, context=context, context_id=context_id,
                history=history, before=before, revision=b ^ f,
                pair_id=f'{i}{f}{c}{q}{w}')
            yield dict(**deepcopy(base), phase='clean', regime=None, after=dict(before))
            for regime in regimes():
                after = dict(zip(REGISTERS, regime, strict=True), W=w)
                yield dict(**deepcopy(base), phase='intervention', regime=list(regime), after=after)


def encode(semantic, mapping):
    return WORDS[bit(semantic) ^ bit(mapping)]


def decode(word, mapping):
    if type(word) is not str or word not in WORDS:
        raise ValueError('Invalid encoded reference report')
    return WORDS.index(word) ^ bit(mapping)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
        allow_nan=False).encode()).hexdigest()


def strict_loads(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result: raise ValueError('Duplicate JSON key')
            result[key] = value
        return result
    def reject(value):
        raise ValueError('Nonfinite JSON constant')
    def finite(value):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError('Nonfinite JSON value')
        if isinstance(value, dict):
            for child in value.values(): finite(child)
        if isinstance(value, list):
            for child in value: finite(child)
    result = json.loads(text, object_pairs_hook=pairs, parse_constant=reject)
    finite(result)
    return result
