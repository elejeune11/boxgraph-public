"""Fig. 4C (PDF p. 6), in vitro model 3: the flow at the vertical dashed line (the caption's Re = 500
transition); `at` is the Re the caption gives the line.

Read by the shared code in _fig4.py; tick labels matched: x [50, 100, 150, 200], y [20, 40, 60, 80] (bottom to top).
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("morris2021_fig4", Path(__file__).with_name("_fig4.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


X_LABELS = [50, 100, 150, 200]
Y_LABELS = [20, 40, 60, 80]


def read(image, at):
    return _mod().read_dash(image, at, X_LABELS, Y_LABELS)
