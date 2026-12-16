"""Fig. 2 (p. 4): the solid line (Eq. 4, power 6), below I/I_inf = 0.1 where it is clear of the
dense band of points. See _fig2.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.solid(image, at)
