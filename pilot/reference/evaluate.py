"""Separate evaluator expectations; neither reporters nor classifier import it."""

EXPECTED = {'s00': 'T', 's01': 'H_xor_J', 's02': 'C', 's03': 'Q',
            's04': 'T_or_H_xor_J', 's05': 'zero'}
DEPENDENCIES = {'s00': [1024, 0, 0, 0, 0], 's01': [0, 1024, 1024, 0, 0],
    's02': [0, 0, 0, 1024, 0], 's03': [0, 0, 0, 0, 1024],
    's04': [512, 512, 512, 0, 0], 's05': [0, 0, 0, 0, 0]}


def evaluate(summary):
    systems = summary['systems']
    if set(systems) != set(EXPECTED): raise ValueError('Missing evaluator systems')
    checks = {}
    for key, expected in EXPECTED.items():
        row = systems[key]
        checks[key] = dict(pattern_matches=row['pattern'] == expected,
            exclusive_T_matches=row['exclusive_T'] == (key == 's00'),
            dependency_counts_match=list(row['context_edges_changed_out_of_1024'].values()) == DEPENDENCIES[key],
            clean_correct_matches=row['clean_correct'] == (64 if key in ('s00', 's01', 's04') else 32),
            confounded_correct_matches=row['confounded_correct'] == (8 if key == 's05' else 16),
            single_T_flip_matches=row['clean_T_flips_changed'] == (64 if key == 's00' else 32 if key == 's04' else 0))
    return dict(passed=all(all(row.values()) for row in checks.values()), checks=checks,
        expected_patterns=EXPECTED, chance='50% for clean balanced binary accuracy; none for exhaustive software conformance',
        implication='software_conformance_only_no_natural_model_qualification')
