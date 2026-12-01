"""Fig. 4 (top) (PDF p. 7): <v> against grad E, the downward triangles, E = 1 kPa; template from its legend entry. See _gp.py."""
import importlib.util
from pathlib import Path

SPEC = {"x": {"labels": [2.5, 5, 7.5, 10, 12.5], "at_left": 0, "at_right": 15}, "y": {"labels": [0, 0.1, 0.2, 0.3], "at_top": 0.4}, "template": [13.45, 14.05, 0.272, 0.299], "solid_check": False, "min_score": 0.85}


def read(image, at):
    sp = importlib.util.spec_from_file_location("harland2011_gp", Path(__file__).with_name("_gp.py"))
    gp = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(gp)
    return gp.read_markers(image, at, SPEC)
