"""Fig. 3 (top) (PDF p. 6): k_sf against E, the panel's one solid curve. See _gp.py."""
import importlib.util
from pathlib import Path

SPEC = {"x": {"labels": [2, 4, 6, 8, 10, 12, 14, 16, 18], "at_left": 0, "at_right": 20}, "y": {"labels": [1, 2, 3, 4, 5], "at_bottom": 0}, "scale": 1e-4}


def read(image, at):
    sp = importlib.util.spec_from_file_location("harland2011_gp", Path(__file__).with_name("_gp.py"))
    gp = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(gp)
    return gp.read_curve(image, at, SPEC)
