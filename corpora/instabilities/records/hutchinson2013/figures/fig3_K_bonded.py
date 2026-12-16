"""Fig. 3 (p. 7): the K curve labelled U1 = 0 (the flatter curve).

Reading by the shared code in _fig.py with the panel spec in _panels.py (calibration and intervals
are described in _fig.py's docstring). Seeded on each side of the crossing at r = 1: at r = 2.3 the line nearest K = 1.0, at r = 0.4 the line nearest K = -1.5.
"""
import importlib.util
from pathlib import Path

PANEL = "fig3"
SEEDS = [[2.3, 'near', 1.0], [0.4, 'near', -1.5]]


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _load("_fig").read_curve(image, at, _load("_panels").spec(PANEL, seeds=SEEDS))
