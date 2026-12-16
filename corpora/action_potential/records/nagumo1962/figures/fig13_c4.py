"""Fig. 13 (p. 7): curve 4 (beta = 0.44490), the tail that falls away below xi = -2 and ends above its
label; seeded at tau = 4.2, xi = -4. See _traj.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (4.2, -4.0), what="Fig. 13, curve 4")
