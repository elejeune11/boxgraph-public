"""Fig. 5 (PDF p. 7): territorial MBF_MCE against MBF_PET during hyperemia, the solid circles.

Shared code in _scatter.py. Tick labels matched: x 0, 1, ..., 5; y 0, 1, ..., 5.
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("vogel2005_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().filled_points(image, [0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5])
