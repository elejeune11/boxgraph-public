"""Fig. 4: the navy filled squares on the solid line (collagen gel, creep time 3600 s).
Axes calibrated from the image (log10 x axis from its major tick marks, y axis from its tick marks), matched to
the printed labels x [1, 10, 100], y [0, 0.2, 0.4, 0.6, 0.8]. Method: _mk.read_series (see _mk.py). The squares
at 20-80 Pa lie under the semi-transparent green band, which shifts their colour, hence the wider tolerance;
the purple fibrin triangles are further from the navy than it."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_series(image, (0, 23, 130), [1, 10, 100], [0, 0.2, 0.4, 0.6, 0.8], at=at, xlog=True, tol=60,
                         xdepth=45, ink_thr=160.0, open_px=25, snap=1.3)
