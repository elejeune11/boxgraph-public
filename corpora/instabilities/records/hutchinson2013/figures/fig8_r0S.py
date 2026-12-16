"""Fig. 8 (p. 12): the r0S curve (rising from 1).

Reading by the shared code in _fig.py with the panel spec in _panels.py (calibration and intervals
are described in _fig.py's docstring). Seed: the line nearest 1.62 at 1/mu_R = 3. It crosses the
(r_F)_C line near 1/mu_R = 3.3, where no value is read.
"""
import importlib.util
from pathlib import Path

PANEL = "fig8"
SEEDS = [[3.0, "near", 1.62]]


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _load("_fig").read_curve(image, at, _load("_panels").spec(PANEL, seeds=SEEDS))
