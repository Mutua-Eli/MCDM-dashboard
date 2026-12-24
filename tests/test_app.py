"""Run the real Streamlit app without a browser."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize("script", ["app.py", "App3.py"])
def test_app_loads_and_ranks(script):
    """Regression: App3.py raised NameError as soon as the page opened."""
    app = AppTest.from_file(str(ROOT / script), default_timeout=60).run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception and not app.error
    scores, ranks = app.dataframe[-2].value, app.dataframe[-1].value
    assert ranks["TOPSIS"].idxmin() == scores["TOPSIS"].idxmax() == "A2"


def test_all_methods_and_cost_criteria():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    app.sidebar.multiselect[0].set_value(["TOPSIS", "SAW", "MABAC", "ARAS"])
    app.sidebar.radio[1].set_value("Cost")
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert list(app.dataframe[-1].value.columns) == ["TOPSIS", "SAW", "MABAC", "ARAS"]


def test_no_method_selected_gives_a_warning():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    app.sidebar.multiselect[0].set_value([])
    app.button[0].click().run()
    assert not app.exception and app.warning
