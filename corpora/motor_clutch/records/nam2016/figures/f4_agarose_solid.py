"""Fig. 4: the dark red filled diamonds on the solid line (agarose gel; solid lines are 3600 s by the caption).
Axes calibrated from the image (log10 x axis from its major tick marks, y axis from its tick marks), matched to
the printed labels x [1, 10, 100], y [0, 0.2, 0.4, 0.6, 0.8]. Method: _mk.read_series (see _mk.py). The line is
about as thick as a diamond is narrow, so the opening is 27 px: the line vanishes, the diamonds stay. The diamond
at 1 Pa is under the open blue square of collagen (300 s) and is not read."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_series(image, (160, 0, 33), [1, 10, 100], [0, 0.2, 0.4, 0.6, 0.8], at=at, xlog=True, tol=45,
                         xdepth=45, ink_thr=160.0, open_px=27, snap=1.3)
