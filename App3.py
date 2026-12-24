"""Kept so that deployments pointing at App3.py keep working. The dashboard is in app.py."""

import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).with_name("app.py")), run_name="__main__")
