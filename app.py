"""Streamlit dashboard for multi-criteria decision making. Run: streamlit run app.py"""

import sys
from pathlib import Path

# Lets Streamlit Cloud run the app without installing the package first.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import matplotlib.pyplot as plt  # noqa: E402
import streamlit as st  # noqa: E402
from pymcdm import visuals  # noqa: E402

from mcdm_dashboard.core import (  # noqa: E402
    DEFAULT_MATRIX,
    METHODS,
    NEEDS_POSITIVE,
    evaluate,
    read_matrix,
    split_matrix,
)

st.set_page_config(page_title="MCDM Dashboard", layout="wide")
st.title("Multi-Criteria Decision Making (MCDM) Dashboard")

st.sidebar.header("1. Upload or edit data")
uploaded = st.sidebar.file_uploader("Upload CSV", type=["csv"], help="Comma or semicolon separated.")
try:
    table = read_matrix(uploaded) if uploaded is not None else DEFAULT_MATRIX
except ValueError as error:
    st.error(f"Could not use this file: {error}")
    st.stop()

st.subheader("Decision matrix")
st.caption("One row per alternative, one column per criterion. Edit the cells or upload a CSV file.")
edited = st.data_editor(table, num_rows="dynamic", width="stretch")
try:
    alternatives, criteria, values = split_matrix(edited)
except ValueError as error:
    st.error(f"Check the decision matrix: {error}")
    st.stop()

st.sidebar.header("2. Criteria")
st.sidebar.caption("Weights are rescaled to sum to 1.")
weights, types = [], []
for criterion in criteria:
    left, right = st.sidebar.columns(2)
    weights.append(left.slider(f"Weight: {criterion}", 0.0, 1.0, 1.0 / len(criteria), key=f"w_{criterion}"))
    kind = right.radio(f"Type: {criterion}", ["Benefit", "Cost"], key=f"t_{criterion}")
    types.append(1 if kind == "Benefit" else -1)

st.sidebar.header("3. Methods")
selected = st.sidebar.multiselect("Choose methods", list(METHODS), default=["TOPSIS", "SAW"])

if st.button("Run MCDM Analysis", type="primary"):
    if not selected:
        st.warning("Select at least one method in the sidebar.")
        st.stop()
    try:
        scores, ranks = evaluate(values, weights, types, selected)
    except ValueError as error:
        st.error(f"The analysis could not run: {error}")
        st.stop()
    shifted = sorted(NEEDS_POSITIVE & set(selected))
    if shifted and (values <= 0).any():
        st.info(
            f"{' and '.join(shifted)} need positive numbers, so criteria containing zero or negative "
            "values were shifted slightly above zero for them."
        )

    scores.index = ranks.index = alternatives
    left, right = st.columns(2)
    left.subheader("Preference scores")
    left.dataframe(scores.round(4), width="stretch")
    right.subheader("Ranking (1 = best)")
    right.dataframe(ranks, width="stretch")

    st.subheader("Polar ranking plot")
    figure, axes = plt.subplots(figsize=(6, 6), subplot_kw={"projection": "polar"})
    visuals.polar_plot([ranks[m].to_numpy() for m in selected], labels=selected, legend_ncol=2, ax=axes)
    axes.set_xticklabels([*map(str, alternatives), ""])
    for extra, line in enumerate(reversed(axes.lines)):  # earlier methods stay visible under equal ranks
        line.set_linewidth(2 + 3 * extra)
        line.set_markersize(6 + 4 * extra)
    _, centre, _ = st.columns([1, 2, 1])
    centre.pyplot(figure, width="content")
    plt.close(figure)
