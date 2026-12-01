"""Fig. 4 (bottom) (PDF p. 7): the upward triangles (E = 0.5 kPa) on the solid (Cell Model) line, at
grad E / E^2 = 0.01 and 0.02 (x 10^-3); the higher upward triangle in each column. The one at 0.01 is
drawn over a downward triangle (a star), the one at 0.02 on the top-right corner of the frame. See _tri.py."""
import importlib.util
from pathlib import Path

SPEC = {"x": {"labels": [0.005, 0.01, 0.015], "at_left": 0, "at_right": 0.02}, "xscale": 1e-3,
        "y": {"labels": [0, 0.01, 0.02, 0.03, 0.04], "at_top": 0.05},
        "geometry": [[0.0118, 0.0132, 0.0068, 0.0112]],
        "kind": "up", "pick": "highest", "ywin": [0.0, 0.05]}


def read(image, at):
    sp = importlib.util.spec_from_file_location("harland2011_tri", Path(__file__).with_name("_tri.py"))
    tri = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(tri)
    return tri.read_triangles(image, at, SPEC)
