"""Fig. 7(C) (p. 11): open circles, away from the stack at rf ~ 0.

Read by the shared code in _evans_pts.py (its docstring says how); the stub gives the printed tick labels
the axes are matched to and the reader's pixel choices (crop at the reading's dpi). The hash pins _evans_pts.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_evans_pts.py")
SHARED_SHA256 = "bbff5522fbbd69b798370c6de4047d284ad715d0f77bdccd4bd1167469eda7a9"

SPEC = {"x": [0, 25000], "x_frame": {"right": 50000}, "y": [20, 10, 0], "tick_len": [15, 80], "min_score": 0.8, "max_inside": 0.55, "rival_margin": 0.0, "shape": {"kind": "circle", "w": 54, "h": 54, "stroke": 7}, "rivals": [{"kind": "triangle", "w": 64, "h": 56, "stroke": 7}], "blank": [[300, 0, 580, 1920]], "core_in": 8, "not_here": [[703, 604]]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_evans_pts.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("evans1997_fig_pts", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_points(image, at, SPEC)
