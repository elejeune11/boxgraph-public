"""Fig. 3 (bottom) (PDF p. 6): <N_sf> against E, the panel's one solid curve. See _gp.py."""
import importlib.util
from pathlib import Path

SPEC = {"x": {"labels": [2, 4, 6, 8, 10, 12, 14, 16, 18], "at_left": 0, "at_right": 20}, "y": {"labels": [10, 20, 30, 40, 50, 60, 70], "at_bottom": 0}}


def read(image, at):
    sp = importlib.util.spec_from_file_location("harland2011_gp", Path(__file__).with_name("_gp.py"))
    gp = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(gp)
    return gp.read_curve(image, at, SPEC)
