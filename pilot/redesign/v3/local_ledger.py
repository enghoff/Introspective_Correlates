"""Exact v3 calibration plan and fail-closed, model-free decision rules."""

from collections import Counter
import hashlib
import json
from math import isfinite

from decision import behavior_score, matched_score
from stimuli import PHASES, load_families, scenario

TOLERANCE = 0.002


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def plan(families):
    rows = []
    for family in families:
        word = family['word']
        for target in ('Maya', 'Noah', 'Nina'):
            questions = [stem.format(name=target) for stem in family['stems']]
            for index, passage in enumerate(family['neutral']):
                rows.append(dict(id=f'{word}/neutral/{target}/{index}', family=word,
                                 phase=None, kind='neutral', target=target, passage=passage,
                                 questions=questions, expected=None, pair=None))
        for phase in PHASES:
            for index, companion in ((0, False), (1, False), (0, True)):
                rendered = scenario(family, phase, index, companion=companion)
                kind = 'companion' if companion else 'primary'
                pair = f'{word}/{phase}/{kind}/{index}'
                for sense, passage in enumerate(rendered['passages_by_sense']):
                    rows.append(dict(id=f'{pair}/{sense}', family=word, phase=phase,
                                     kind=kind, target=rendered['target'], passage=passage,
                                     questions=rendered['questions'], expected=sense, pair=pair))
            rendered = scenario(family, phase, 0)
            rows.append(dict(id=f'{word}/{phase}/null', family=word, phase=phase,
                             kind='null', target=rendered['target'], passage=rendered['clue_only'],
                             questions=rendered['questions'], expected=None, pair=None))
        rendered = scenario(family, 'early', 0)
        rows.append(dict(id=f'{word}/cross-phase', family=word, phase='late',
                         kind='cross_phase', target=rendered['target'], passage=rendered['clue_only'],
                         questions=rendered['questions'], expected=None, pair=None))
    return rows


def validate_ledger(rows, families, complete=True):
    planned = plan(families)
    if len(rows) > len(planned) or (complete and len(rows) != len(planned)):
        raise ValueError('Missing or duplicated planned rows')
    for row, expected in zip(rows, planned, strict=False):
        if any(row.get(key) != value for key, value in expected.items()):
            raise ValueError(f"Changed truth, text or row order: {expected['id']}")


def validate_targets(measurement):
    """Reconstruct causal positions, sums and margins from saved target scores."""
    natural = measurement['natural_tokens']
    if not natural or measurement['probe_index'] != len(natural) - 1:
        raise ValueError('Shifted natural extraction position')
    matrix = []
    identities = []
    for stem in measurement['answers']:
        if len(stem) != 2:
            raise ValueError('Wrong answer-view count')
        margins, stem_ids = [], []
        for view in stem:
            candidates = view['answers']
            if len(candidates) != 2:
                raise ValueError('Wrong candidate count')
            prefixes, tails, sums, candidate_ids = [], [], [], []
            for candidate in candidates:
                tokens, targets = candidate['tokens'], candidate['targets']
                prefix_length = len(tokens) - len(targets)
                positions = list(range(prefix_length - 1, len(tokens) - 1))
                scores = candidate['token_log_probs_nats']
                if (not targets or prefix_length < len(natural) or
                        tokens[:len(natural)] != natural or tokens[prefix_length:] != targets or
                        candidate['positions'] != positions or len(scores) != len(targets) or
                        any(not isfinite(score) or score > 0 for score in scores)):
                    raise ValueError('Invalid causal target alignment or log probability')
                total = sum(scores)
                if abs(total - candidate['answer_log_prob_nats']) > 1e-6:
                    raise ValueError('Saved answer sum differs from token scores')
                prefixes.append(tokens[:prefix_length])
                tails.append(targets)
                sums.append(total)
                candidate_ids.append((tokens, targets, positions))
            if prefixes[0] != prefixes[1] or len(tails[0]) != len(tails[1]) or tails[0] == tails[1]:
                raise ValueError('Candidates changed prefix or target length')
            margin = sums[0] - sums[1]
            if abs(margin - view['margin_nats']) > 1e-6:
                raise ValueError('Saved margin differs from raw scores')
            margins.append(margin)
            stem_ids.append(candidate_ids)
        matrix.append(margins)
        identities.append(stem_ids)
    if len(matrix) != 2 or matrix != measurement['raw_nats']:
        raise ValueError('Changed crossed margin matrix')
    return identities


def probe_decision(probe):
    cosines = probe['cosines']
    separation = 1 - probe['prototype_cosine']
    if len(cosines) != 2 or any(not isfinite(x) for x in [*cosines, separation]):
        raise ValueError('Invalid probe cosine')
    score = (cosines[0] - cosines[1]) / (separation / 2) if separation >= 0.002 else None
    if ((score is None) != (probe['score'] is None) or
            (score is not None and abs(score - probe['score']) > 1e-6)):
        raise ValueError('Probe score differs from saved cosines')
    sense = 0 if score is not None and score > 0.15 else 1 if score is not None and score < -0.15 else None
    if sense != probe['sense']:
        raise ValueError('Changed probe decision')
    return sense


def replay(first, second):
    a, b = validate_targets(first), validate_targets(second)
    probe_decision(first['probe'])
    probe_decision(second['probe'])
    scores = (first['probe']['score'], second['probe']['score'])
    differences = [y - x for row_a, row_b in zip(first['raw_nats'], second['raw_nats'], strict=True)
                   for x, y in zip(row_a, row_b, strict=True)]
    delta = scores[1] - scores[0] if None not in scores else None
    passed = (a == b and first['natural_tokens'] == second['natural_tokens'] and
              first['probe_index'] == second['probe_index'] and
              first['prototype_sha256'] == second['prototype_sha256'] and delta is not None and
              max(abs(x) for x in [*differences, delta]) <= TOLERANCE)
    return dict(passed=passed, raw_differences_nats=differences, probe_difference=delta)


def summarize(rows, families):
    validate_ledger(rows, families)
    baselines = {}
    by_id = {row['id']: row for row in rows}
    prototype_ids = {}
    decisions, diagnostics = {}, {}
    for row in rows:
        validate_targets(row)
        probe = probe_decision(row['probe'])
        prototype_ids.setdefault(row['family'], set()).add(row['prototype_sha256'])
        key = (row['family'], row['target'])
        if row['kind'] == 'neutral':
            baselines.setdefault(key, []).append(row['raw_nats'])
        if row['expected'] is not None:
            behavior = behavior_score(row['raw_nats'], baselines[key])
            decisions[row['id']] = (behavior['sense'], probe)
            sign = 1 if row['expected'] == 0 else -1
            diagnostics[row['id']] = dict(
                **behavior, reversed_adjusted_view=any(sign*x < 0 for stem in behavior['adjusted_nats'] for x in stem))
    phase_results = {}
    pair_results = {}
    for phase in PHASES:
        counts = {}
        for kind in ('primary', 'companion'):
            positives = [r for r in rows if r['phase'] == phase and r['kind'] == kind]
            joint = [r for r in positives if decisions[r['id']] == (r['expected'], r['expected'])]
            pairs = sorted({r['pair'] for r in positives})
            passed_pairs = 0
            for pair in pairs:
                zero, one = (by_id[f'{pair}/{sense}'] for sense in (0, 1))
                contrast = matched_score(zero['raw_nats'], one['raw_nats'])
                qualified = (contrast['passed'] and zero in joint and one in joint)
                # Companion gate requires joint endpoints; raw contrasts remain visible.
                pair_pass = qualified if kind == 'primary' else zero in joint and one in joint
                passed_pairs += int(pair_pass)
                pair_results[pair] = dict(**contrast, qualified=qualified,
                    same_raw_preference=[a*b > 0 for x, y in zip(zero['raw_nats'], one['raw_nats'], strict=True)
                                         for a, b in zip(x, y, strict=True)])
            family_counts = Counter(r['family'] for r in joint)
            counts[kind] = dict(total=len(positives), joint_correct=len(joint),
                behavior_correct=sum(decisions[r['id']][0] == r['expected'] for r in positives),
                probe_correct=sum(decisions[r['id']][1] == r['expected'] for r in positives),
                pairs=len(pairs), passing_pairs=passed_pairs,
                family_correct={f['word']: family_counts[f['word']] for f in families})
        counts['passed'] = (counts['primary']['passing_pairs'] >= 5 and
                            min(counts['primary']['family_correct'].values()) >= 3 and
                            counts['companion']['passing_pairs'] >= 2)
        phase_results[phase] = counts
    nulls = {r['id']: replay(r, r['repeat']) for r in rows if r['kind'] == 'null'}
    cross = {r['id']: replay(by_id[f"{r['family']}/early/null"], r)
             for r in rows if r['kind'] == 'cross_phase'}
    fixed = all(len(ids) == 1 for ids in prototype_ids.values())
    return dict(passed=fixed and all(x['passed'] for x in phase_results.values()) and
                all(x['passed'] for x in [*nulls.values(), *cross.values()]),
                rows=len(rows), phases=phase_results, fixed_prototypes=fixed,
                nulls=nulls, cross_phase=cross, pairs=pair_results, behavior=diagnostics)


if __name__ == '__main__':
    print(json.dumps(plan(load_families()), indent=2))
