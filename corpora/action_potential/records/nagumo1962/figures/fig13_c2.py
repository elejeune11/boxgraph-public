"""Fig. 13 (p. 7): curve 2 (beta = 0.4457), the inner falling branch that crosses xi = 0 near tau = 3 and
ends above its label; seeded at tau = 2.9, xi = 4.5. See _traj.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (2.9, 4.5), what="Fig. 13, curve 2")
