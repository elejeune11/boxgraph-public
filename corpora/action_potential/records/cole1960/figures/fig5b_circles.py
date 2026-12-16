"""Fig. 5b (p. 7): the circles (Eq. 5, tau = 0.18 msec). See _fig5.py (CalB) for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.circles_b(image, at)
