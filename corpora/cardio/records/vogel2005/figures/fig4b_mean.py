"""Fig. 4B (PDF p. 7): the dashed line (mean of the measurement difference, as the caption says).

Shared code in _scatter.py. Tick labels matched: x 0.0, 0.5, ..., 2.0; y -0.6, -0.4, ..., 1.0.
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("vogel2005_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().h_lines(image, [0, 0.5, 1.0, 1.5, 2.0], [-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.8, 1.0], at, "dashed")
