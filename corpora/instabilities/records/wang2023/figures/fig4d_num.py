"""Fig. 4(d) (PDF p. 7): the blue 'Num' dots and bars (numerical lambda(t)), read level by level
with _bars.staircase. Calibration as fig4d_theory.py (x ticks 125..500, y ticks 0.12 and 0.16).
The legend dot (upper left) is left out; the inset profiles (thin blue lines) are removed by the
opening; the 0.20 level is cut in two by the Theory line and so read twice."""
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location("wang2023_" + name, Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = _load("_common")
B = _load("_bars")


def read(image, at):
    cal = C.Cal(image, [125, 250, 375, 500], [0.12, 0.16])
    return B.staircase(image, cal, C.color(image, "blue_marker"), 12, exclude=[(0.0, 0.0, 0.12, 0.12)])
