"""Fig. 4A (PDF p. 7): segmental MBF_MCE against MBF_PET at rest, every filled marker found (dense cluster: hidden markers are not found).

Shared code in _scatter.py. Tick labels matched: x 0.0, 0.5, ..., 2.0; y 0.0, 0.5, ..., 2.0.
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("vogel2005_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().filled_points(image, [0, 0.5, 1.0, 1.5, 2.0], [0, 0.5, 1.0, 1.5, 2.0])
