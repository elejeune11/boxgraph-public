"""Fig. 2 B2 (PDF p. 4): rBV of filter two against pump flow, every filled marker.

Shared code in _scatter.py. Tick labels matched: x 0, 50, ..., 250; y 0.0, 0.1, ..., 0.7.
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("vogel2005_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().filled_points(image, [0, 50, 100, 150, 200, 250], [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7])
