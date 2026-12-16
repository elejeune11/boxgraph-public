"""Fig. 5(a) (p. 10): the eps_C curve for r0S = 1/2, the top line, apart from the other three for 1/mu_R > 20.

Reading by the shared code in _fig.py with the panel spec in _panels.py (calibration and intervals
are described in _fig.py's docstring). The y axis has only two labelled ticks (0.01 and 0.10), so its
misfit cannot be measured and is taken as zero. Seed: the topmost run of ink at 1/mu_R = 100.
"""
import importlib.util
from pathlib import Path

PANEL = "fig5a"
SEEDS = [[100.0, -1]]


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _load("_fig").read_curve(image, at, _load("_panels").spec(PANEL, seeds=SEEDS))
