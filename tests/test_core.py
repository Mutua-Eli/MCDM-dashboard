import io
from pathlib import Path

import numpy as np
import pytest

from mcdm_dashboard.core import DEFAULT_MATRIX, METHODS, evaluate, make_positive, read_matrix, split_matrix

SAMPLES = Path(__file__).parents[1] / "data" / "sample"


def test_rank_one_is_the_highest_score():
    """Regression: app.py used argsort(-score) + 1, which ranked the best option last."""
    _, _, values = split_matrix(DEFAULT_MATRIX)
    scores, ranks = evaluate(values, np.ones(5), np.ones(5), METHODS)
    for method in METHODS:
        assert ranks[method].idxmin() == scores[method].idxmax()
    assert ranks["TOPSIS"].tolist() == [3, 1, 2]


def test_topsis_matches_a_hand_calculation():
    # Min-max columns are [0, .5, 1] and [1, .5, 0]; weights .75/.25.
    scores, _ = evaluate([[0, 0], [5, 5], [10, 10]], [3, 1], [1, -1], ["TOPSIS"])
    np.testing.assert_allclose(scores["TOPSIS"], [0.25, 0.5, 0.75])


@pytest.mark.parametrize(
    "name, shape", [("water_projects.csv", (3, 6)), ("alternatives_semicolon.csv", (9, 7))]
)
def test_both_delimiters_are_read(name, shape):
    """Regression: App3.py forced ';' and could not read the comma-separated sample."""
    table = read_matrix(SAMPLES / name)
    assert table.shape == shape
    _, criteria, values = split_matrix(table)
    n = len(criteria)
    _, ranks = evaluate(values, np.ones(n), np.ones(n), METHODS)
    assert ranks.min().eq(1).all()


def test_only_columns_with_nonpositive_values_are_shifted():
    out = make_positive(np.array([[1.0, 0.0, -5.0], [2.0, 3.0, 5.0]]))
    np.testing.assert_allclose(out[:, 0], [1, 2])
    assert (out > 0).all()
    np.testing.assert_allclose(np.diff(out, axis=0), [[1, 3, 10]])


def test_ties_share_a_rank():
    _, ranks = evaluate([[1, 1], [2, 2], [2, 2]], [1, 1], [1, 1], METHODS)
    assert ranks["SAW"].tolist() == [3, 1, 1]


def test_constant_criterion_has_no_effect():
    a, _ = evaluate([[1, 7], [2, 7], [4, 7]], [1, 1], [1, 1], METHODS)
    b, _ = evaluate([[1], [2], [4]], [1], [1], METHODS)
    np.testing.assert_allclose(a, b)
    assert np.isfinite(a).all().all()


@pytest.mark.parametrize(
    "values, weights, types",
    [([[1, 2], [3, 4]], [0, 0], [1, 1]), ([[1, 2], [3, 4]], [1], [1]), ([[1, 1], [1, 1]], [1, 1], [1, 1])],
)
def test_bad_input_is_explained(values, weights, types):
    with pytest.raises(ValueError):
        evaluate(values, weights, types, METHODS)


@pytest.mark.parametrize("text", ["a\n1\n2\n", ""])
def test_unusable_csv_is_rejected(text):
    with pytest.raises(ValueError):
        read_matrix(io.StringIO(text))


def test_text_in_a_criterion_is_named():
    with pytest.raises(ValueError, match="cost"):
        split_matrix(read_matrix(io.StringIO("alt,cost\nA,10\nB,cheap\n")))
