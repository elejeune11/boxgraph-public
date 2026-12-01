"""Fig. 4 (bottom) (PDF p. 7): the solid line (Cell Model), the upper of the two lines. See _gp.py."""
import importlib.util
from pathlib import Path

SPEC = {"x": {"labels": [0.005, 0.01, 0.015], "at_left": 0, "at_right": 0.02}, "xscale": 1e-3, "y": {"labels": [0, 0.01, 0.02, 0.03, 0.04], "at_top": 0.05}, "blank": [[0, 0.0068, 0.0405, 0.051]], "n": 2, "rank": 0}


def read(image, at):
    sp = importlib.util.spec_from_file_location("harland2011_gp", Path(__file__).with_name("_gp.py"))
    gp = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(gp)
    return gp.read_ranked(image, at, SPEC)
