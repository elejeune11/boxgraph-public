"""Fig. 4(a) (p. 9): histogram bars, rupture events against force, rf = 0.0024.

Read by the shared code in _evans_pts.py (its docstring says how); the stub gives the printed tick labels
the axes are matched to and the reader's pixel choices (crop at the reading's dpi). The hash pins _evans_pts.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_evans_pts.py")
SHARED_SHA256 = "bbff5522fbbd69b798370c6de4047d284ad715d0f77bdccd4bd1167469eda7a9"

SPEC = {"x": [0.005, 0.015, 0.025, 0.035], "x_on_axis": 0.0, "y": [40, 30, 20, 10, 0]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_evans_pts.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("evans1997_fig_pts", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_histogram(image, at, SPEC)
