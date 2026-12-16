"""Fig. 4 (p. 7): the traction-displacement curve for r = 0.25, line 1 from the bottom on both sides of the origin.

Reading by the shared code in _fig.py with the panel spec in _panels.py (calibration and intervals
are described in _fig.py's docstring). Seeds: line 1 from the bottom at U2(0)/l = -0.05 and at
+0.05; each value is read on the trace from the seed on its own side of the origin, so no trace is
followed through the crossing at 0.
"""
import importlib.util
from pathlib import Path

PANEL = "fig4"
# the line nearest -0.067 at -0.05 and nearest 0.047 at +0.055 (the markers drawn along the lines
# add short runs of ink below them, so lines are not counted from the bottom)
SEEDS = [[-0.05, "near", -0.067], [0.055, "near", 0.047]]


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _load("_fig").read_curve(image, at, _load("_panels").spec(PANEL, seeds=SEEDS))
