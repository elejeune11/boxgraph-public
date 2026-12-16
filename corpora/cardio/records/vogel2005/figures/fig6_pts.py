"""Fig. 6 (PDF p. 8): MPR (MCE) against CFVR (Doppler) of the patients, every filled marker.

Shared code in _scatter.py. Tick labels matched: x 1.0, 1.5, ..., 4.0; y 1.0, 1.5, ..., 4.0.
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("vogel2005_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().filled_points(image, [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0], [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0])
