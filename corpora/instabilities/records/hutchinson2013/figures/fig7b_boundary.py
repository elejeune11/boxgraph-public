"""Fig. 7(b) (p. 11): the boundary b = 0 between stable and unstable bifurcation.

Reading by the shared code in _fig.py with the panel spec in _panels.py (calibration and intervals
are described in _fig.py's docstring). Seed: the lowest line at r0S = 1.5.
"""
import importlib.util
from pathlib import Path

PANEL = "fig7b"
SEEDS = [[1.5, 0]]


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _load("_fig").read_curve(image, at, _load("_panels").spec(PANEL, seeds=SEEDS))
