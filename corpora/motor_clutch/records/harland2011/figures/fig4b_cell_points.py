"""Fig. 4 (bottom) (PDF p. 7): the downward triangles (E = 1 kPa) on the solid (Cell Model) line, at
grad E / E^2 = 0.0025 ... 0.015 (x 10^-3); the higher downward triangle in each column. See _tri.py."""
import importlib.util
from pathlib import Path

SPEC = {"x": {"labels": [0.005, 0.01, 0.015], "at_left": 0, "at_right": 0.02}, "xscale": 1e-3,
        "y": {"labels": [0, 0.01, 0.02, 0.03, 0.04], "at_top": 0.05},
        "geometry": [[0.0118, 0.0132, 0.0068, 0.0112]],
        "kind": "down", "pick": "highest", "ywin": [0.0, 0.05]}


def read(image, at):
    sp = importlib.util.spec_from_file_location("harland2011_tri", Path(__file__).with_name("_tri.py"))
    tri = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(tri)
    return tri.read_triangles(image, at, SPEC)
