"""Fig. 4: the dark green filled circles on the dash-dotted line (rBM matrix, creep time 1200 s).
Axes calibrated from the image (log10 x axis from its major tick marks, y axis from its tick marks), matched to
the printed labels x [1, 10, 100], y [0, 0.2, 0.4, 0.6, 0.8]. Method: _mk.read_series (see _mk.py)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_series(image, (0, 92, 0), [1, 10, 100], [0, 0.2, 0.4, 0.6, 0.8], at=at, xlog=True, tol=45,
                         xdepth=45, ink_thr=160.0, open_px=25, snap=1.3)
