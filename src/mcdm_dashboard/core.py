"""Reading, checking and scoring a decision matrix. No Streamlit code here."""

from __future__ import annotations

from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd
from pymcdm.methods import ARAS, MABAC, TOPSIS, WSM
from scipy.stats import rankdata

# SAW (simple additive weighting) is another name for the weighted sum model.
METHODS = {"TOPSIS": TOPSIS, "SAW": WSM, "MABAC": MABAC, "ARAS": ARAS}
# These methods divide by column sums and reject values that are not positive.
NEEDS_POSITIVE = {"SAW", "ARAS"}
OFFSET = 1e-6

DEFAULT_MATRIX = pd.DataFrame(
    {
        "alternative": ["A1", "A2", "A3"],
        "discharge": [2.5, 3.0, 4.0],
        "cost": [50, 60, 80],
        "wetlands": [0.9, 0.6, 0.1],
        "forest": [0.1, 0.6, 0.3],
        "social acceptance": [0.17, 0.83, 0.50],
    }
)


def read_matrix(source) -> pd.DataFrame:
    """Read a CSV whose first column names the alternatives. The delimiter is detected."""
    try:
        raw = source.read() if hasattr(source, "read") else Path(source).read_bytes()
        text = raw.decode("utf-8-sig") if isinstance(raw, bytes) else raw
        header = text.lstrip().partition("\n")[0]
        delimiter = max(",;\t", key=header.count)
        table = pd.read_csv(StringIO(text), sep=delimiter, skipinitialspace=True)
    except (OSError, UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
        raise ValueError(f"could not read the CSV file: {error}") from error
    if table.shape[1] < 2:
        raise ValueError("found a single column; separate the columns with ',' or ';'")
    return table.rename(columns=lambda name: str(name).strip())


def split_matrix(table: pd.DataFrame) -> tuple[list[str], list[str], np.ndarray]:
    """Alternatives, criteria and numeric values of a decision matrix."""
    table = table.dropna(how="all")
    if len(table) < 2 or table.shape[1] < 2:
        raise ValueError("enter at least two alternatives and one criterion")
    values = table.iloc[:, 1:].apply(pd.to_numeric, errors="coerce")
    bad = [str(c) for c in values.columns if not np.isfinite(values[c]).all()]
    if bad:
        raise ValueError(f"missing or non-numeric values in: {', '.join(bad)}")
    return table.iloc[:, 0].astype(str).tolist(), list(values.columns), values.to_numpy(float)


def normalise_weights(weights) -> np.ndarray:
    weights = np.asarray(weights, dtype=float)
    if np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError("weights must not be negative, and at least one must be above zero")
    return weights / weights.sum()


def make_positive(values: np.ndarray) -> np.ndarray:
    """Shift only the criteria that contain zero or negative values, each by its own minimum."""
    low = values.min(axis=0)
    return values + np.where(low <= 0, OFFSET - low, 0.0)


def evaluate(values, weights, types, methods) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Preference scores and ranks (1 = best, ties share a rank), one column per method.

    ``types`` holds 1 for a benefit criterion and -1 for a cost criterion.
    """
    values = np.asarray(values, dtype=float)
    weights, types = normalise_weights(weights), np.asarray(types)
    if not values.shape[1] == len(weights) == len(types):
        raise ValueError("give one weight and one type per criterion")
    # A criterion that is equal everywhere cannot separate the alternatives.
    varies = np.ptp(values, axis=0) > 0
    if not (varies & (weights > 0)).any():
        raise ValueError("all alternatives are identical in every weighted criterion")
    values, weights, types = values[:, varies], normalise_weights(weights[varies]), types[varies]

    scores, ranks = {}, {}
    for name in methods:
        data = make_positive(values) if name in NEEDS_POSITIVE else values
        score = np.asarray(METHODS[name]()(data, weights, types), dtype=float).ravel()
        if not np.isfinite(score).all():
            raise ValueError(f"{name} returned invalid scores for this matrix")
        scores[name] = score
        # Rounding keeps floating-point noise from splitting real ties.
        ranks[name] = rankdata(-score.round(12), method="min").astype(int)
    return pd.DataFrame(scores), pd.DataFrame(ranks)
