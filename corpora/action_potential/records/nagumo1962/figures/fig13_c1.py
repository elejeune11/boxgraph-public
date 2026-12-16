"""Fig. 13 (p. 7): curve 1 (beta = 0.437), the branch that leaves the hump upward near tau = 1.8 and ends
under its label; seeded at tau = 2.2, xi = 13.5. See _traj.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (2.2, 13.5), what="Fig. 13, curve 1")
