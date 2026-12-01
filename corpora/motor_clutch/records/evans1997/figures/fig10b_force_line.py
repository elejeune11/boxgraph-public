"""Fig. 10(B) (p. 13): the thick dashed line marked f = 280 pN.

Read by the shared code in _evans_pts.py (its docstring says how); the stub gives the printed tick labels
the axes are matched to and the reader's pixel choices (crop at the reading's dpi). The hash pins _evans_pts.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_evans_pts.py")
SHARED_SHA256 = "bbff5522fbbd69b798370c6de4047d284ad715d0f77bdccd4bd1167469eda7a9"

SPEC = {"x": [0.0, 0.5, 1.0, 1.5], "y": [-40, -60, -80, -100], "ends": [[1056, 534], [2100, 1650]]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_evans_pts.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("evans1997_fig_pts", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_dashed_line(image, at, SPEC)
