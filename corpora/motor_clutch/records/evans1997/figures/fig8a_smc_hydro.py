"""Fig. 8(A) (p. 12): open triangles (3-D, strong hydrodynamics).

Read by the shared code in _evans_pts.py (its docstring says how); the stub gives the printed tick labels
the axes are matched to and the reader's pixel choices (crop at the reading's dpi). The hash pins _evans_pts.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_evans_pts.py")
SHARED_SHA256 = "bbff5522fbbd69b798370c6de4047d284ad715d0f77bdccd4bd1167469eda7a9"

SPEC = {"x": [-10, -5, 0], "x_frame": {"right": 5}, "y": [5, 0, -5, -10, -15], "tick_len": [15, 80], "min_score": 0.9, "max_inside": 0.55, "rival_margin": 0.03, "shape": {"kind": "triangle", "w": 84, "h": 70, "stroke": 8}, "rivals": [{"kind": "square", "w": 70, "h": 66, "stroke": 8}], "blank": [[500, 1580, 2900, 1760]], "core_in": 8}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_evans_pts.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("evans1997_fig_pts", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_points(image, at, SPEC)
