"""Fig. 9 (p. 12): the u2^(2) curve for r0S = 3/2.

Reading by the shared code in _fig.py with the panel spec in _panels.py (calibration and intervals
are described in _fig.py's docstring). Seed: the 2-th line from the bottom at 1/mu_R = 10 (the order of the labels 1/2, 1, 3/2, 2 from the top).
"""
import importlib.util
from pathlib import Path

PANEL = "fig9"
SEEDS = [[10.0, 1]]


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _load("_fig").read_curve(image, at, _load("_panels").spec(PANEL, seeds=SEEDS))
