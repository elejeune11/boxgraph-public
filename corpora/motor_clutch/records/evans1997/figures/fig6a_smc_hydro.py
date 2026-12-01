"""Fig. 6(A) (p. 11): open triangles (strong hydrodynamics).

Read by the shared code in _evans_pts.py (its docstring says how); the stub gives the printed tick labels
the axes are matched to and the reader's pixel choices (crop at the reading's dpi). The hash pins _evans_pts.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_evans_pts.py")
SHARED_SHA256 = "bbff5522fbbd69b798370c6de4047d284ad715d0f77bdccd4bd1167469eda7a9"

SPEC = {"x": [-10, -5, 0], "x_frame": {"right": 5}, "y": [5, 0, -5, -10, -15], "tick_len": [15, 80], "min_score": 0.9, "max_inside": 0.55, "rival_margin": 0.03, "shape": {"kind": "triangle", "w": 64, "h": 56, "stroke": 7}, "rivals": [{"kind": "square", "w": 54, "h": 52, "stroke": 7}], "blank": [[270, 1610, 2600, 1748]], "core_in": 8, "not_here": [[1184, 770]]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_evans_pts.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("evans1997_fig_pts", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_points(image, at, SPEC)
