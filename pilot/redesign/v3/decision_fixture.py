"""Model-free controls for the crossed lexical scoring proposal."""

from decision import behavior_score, matched_score


def add(left, right):
    return [[a + b for a, b in zip(row_a, row_b, strict=True)]
            for row_a, row_b in zip(left, right, strict=True)]


def test_crossed_scores():
    # Wording priors strongly disagree before correction. The outlying neutral
    # value must stay visible in the raw ledger without driving the median.
    bias = [[9, -9], [-5, 5]]
    neutral = [bias, add(bias, [[100, 0], [0, 100]]), add(bias, [[-1, -1], [-1, -1]])]
    zero = add(bias, [[1, 2], [2, 1]])
    one = add(bias, [[-1, -2], [-2, -1]])
    assert behavior_score(zero, neutral)["sense"] == 0
    assert behavior_score(one, neutral)["sense"] == 1
    assert behavior_score(bias, neutral)["sense"] is None
    assert matched_score(zero, one)["passed"]
    assert not matched_score(one, zero)["passed"]
    assert not matched_score(bias, bias)["passed"]

    # An average can remain correct despite one reversed raw paired contrast.
    broken = add(bias, [[-2, 4], [2, 1]])
    assert behavior_score(broken, neutral)["sense"] == 0
    assert not matched_score(broken, one)["passed"]

    for malformed in ([[1]], [[float('nan'), 0], [0, 0]]):
        try:
            behavior_score(malformed, neutral)
        except ValueError:
            continue
        raise AssertionError("Malformed margin matrix passed")


if __name__ == '__main__':
    test_crossed_scores()
    print('Crossed scoring recovered known shifts and rejected a reversed pairing, null and invalid margins.')
