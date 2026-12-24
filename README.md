# Multi-Criteria Decision-Making (MCDM) Dashboard

[![CI](https://github.com/Eli-M-tech/MCDM-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/Eli-M-tech/MCDM-dashboard/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

Choosing between project alternatives usually means trading cost against environmental and social criteria. This Streamlit app ranks alternatives with four multi-criteria decision-making methods side by side, so you can see whether the ranking depends on the method or on the weights.

![Dashboard with a decision matrix, scores, ranking and polar plot](docs/dashboard.png)

## Quick start

```bash
git clone https://github.com/Eli-M-tech/MCDM-dashboard.git
cd MCDM-dashboard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

1. Edit the matrix in the page or upload a CSV file, separated by commas or semicolons. The first column names the alternatives and the others are criteria. Two examples are in `data/sample/`.
2. In the sidebar, give each criterion a weight and mark it as a benefit or a cost.
3. Choose the methods and press **Run MCDM Analysis**.

With the built-in example, equal weights and every criterion as a benefit:

| Alternative | TOPSIS score | TOPSIS rank | SAW score | SAW rank |
|---|---|---|---|---|
| A1 | 0.333 | 3 | 0.260 | 3 |
| A2 | 0.614 | 1 | 0.432 | 1 |
| A3 | 0.550 | 2 | 0.308 | 2 |

## Methods

TOPSIS, SAW (also called the weighted sum model), MABAC and ARAS, computed with [pymcdm](https://pypi.org/project/pymcdm/).

- Weights are rescaled to sum to 1. Tied alternatives share a rank.
- SAW and ARAS need positive numbers. A criterion with zero or negative values is shifted slightly above zero for these two methods, and the app says so.
- A criterion that is the same for every alternative is ignored.

## Repository structure

```text
├── app.py                      Streamlit page
├── App3.py                     forwards to app.py, for older deployments
├── src/mcdm_dashboard/core.py  reading, checking and scoring
├── data/sample/                two example matrices
├── tests/                      scoring tests and headless runs of the app
└── notebooks/                  satellite rainfall validation
```

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## Satellite rainfall notebook

`notebooks/satellite_rainfall_validation.ipynb` compares CMORPH satellite rainfall with rain gauges and corrects its bias. Install its packages with `pip install -r notebooks/requirements.txt`. The input files are not included.

It is adapted by Mutua Eli from a course notebook by Dr. Claudia Bertini (IHE Delft, Module 218, Flood modelling I). The MIT licence of this repository does not apply to it.

The MIT licence of this repository does not apply to this notebook.
