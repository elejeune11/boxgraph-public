"""Fig. 3, inferior basal panel (PDF p. 6): the solid circles after microbubble destruction (t from 3 s on): the refill points.

Shared code in _fig3.py. Tick labels matched: x 0, 2, ..., 14 s; lower y segment 0, 1; upper y segment 3, 4, ..., 12 (the label 2 sits at the axis break and has no tick).
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("vogel2005_fig3", Path(__file__).with_name("_fig3.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


UP = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12]


def read(image, at):
    return _mod().circles(image, UP, 3.0, 99.0)
