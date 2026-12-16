"""Fig. 14 (p. 7): the common trajectory of curves 2-5 (beta = 0.?14, 0.944, 0.93?, 0.938), left of
curve 1 on the falling side; seeded at tau = 3.25, xi = 4. See _traj.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (3.25, 4.0), what="Fig. 14, common line of curves 2-5")
