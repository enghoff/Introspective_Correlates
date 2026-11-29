"""Strict finite-number audit layered over the unchanged measured syntax scorer."""

import json
from math import isfinite
from pathlib import Path
import sys

SYNTAX = Path(__file__).resolve().parents[1]/'syntax'
sys.path.insert(0, str(SYNTAX))
from run_screen import audit


def finite_values(value, location='$'):
    count = 0
    if isinstance(value, float):
        if not isfinite(value):
            raise ValueError(f'Nonfinite numeric value at {location}')
        return 1
    if isinstance(value, int) and not isinstance(value, bool):
        return 1
    if isinstance(value, dict):
        for key, child in value.items():
            count += finite_values(child, f'{location}.{key}')
    elif isinstance(value, list):
        for index, child in enumerate(value):
            count += finite_values(child, f'{location}[{index}]')
    return count


def strict_loads(text):
    def reject_constant(constant):
        raise ValueError(f'Nonstandard JSON numeric constant: {constant}')
    value = json.loads(text, parse_constant=reject_constant)
    finite_values(value)  # Also rejects finite JSON syntax overflowing to inf.
    return value


def strict_audit(output):
    checked = {}
    for name in ('manifest.json', 'summary.json', 'encoded-plan.json'):
        value = strict_loads((output/name).read_text(encoding='utf-8'))
        checked[name] = finite_values(value)
    events = (output/'events.jsonl').read_text(encoding='utf-8').splitlines()
    checked['events.jsonl'] = sum(finite_values(strict_loads(line)) for line in events)
    result = audit(output)
    return dict(finite_numeric_fields=True, numeric_values_checked=checked,
                outer_event_rows=len(events), **result)


if __name__ == '__main__':
    print(json.dumps(strict_audit(Path(sys.argv[1])), indent=2, allow_nan=False))
