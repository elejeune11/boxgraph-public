"""Fig. 3b (p. 5): the circles (Eq. 6, t0 = 0.29 msec, tau = 0.2 msec). See _fig3.py (CalB) for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.circles_b(image, at)
