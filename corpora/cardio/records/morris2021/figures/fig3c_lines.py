"""Fig. 3C (PDF p. 5), Q_Dop - Q_Exp, all flow rates: the three horizontal lines, at = -1 (lower limit of agreement),
0 (bias, solid), 1 (upper limit).

Read by the shared code in _fig3.py; tick labels matched: x [50, 100, 150, 200], y [-40, -20, 0, 20, 40, 60] (bottom to top).
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("morris2021_fig3", Path(__file__).with_name("_fig3.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


X_LABELS = [50, 100, 150, 200]
Y_LABELS = [-40, -20, 0, 20, 40, 60]


def read(image, at):
    return _mod().read_lines(image, at, X_LABELS, Y_LABELS)
