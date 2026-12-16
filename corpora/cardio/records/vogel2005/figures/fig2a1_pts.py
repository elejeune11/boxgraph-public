"""Fig. 2 A1 (PDF p. 4): beta of filter one against pump flow, every filled marker.

Shared code in _scatter.py. Tick labels matched: x 0, 50, ..., 250; y 0, 20, ..., 140.
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("vogel2005_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().filled_points(image, [0, 50, 100, 150, 200, 250], [0, 20, 40, 60, 80, 100, 120, 140])
