"""Fig. 5 (bottom) (PDF p. 7): <v> against E, curve 2 of 4 from the top (grad E = 10 Pa/um in the legend). See _gp.py."""
import importlib.util
from pathlib import Path

SPEC = {"x": {"labels": [2, 4, 6, 8, 10, 12, 14, 16, 18], "at_left": 0, "at_right": 20}, "y": {"labels": [0, 0.01, 0.02, 0.03]}, "blank": [[12.3, 20, 0.0215, 0.04]], "n": 4, "rank": 1}


def read(image, at):
    sp = importlib.util.spec_from_file_location("harland2011_gp", Path(__file__).with_name("_gp.py"))
    gp = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(gp)
    return gp.read_ranked(image, at, SPEC)
