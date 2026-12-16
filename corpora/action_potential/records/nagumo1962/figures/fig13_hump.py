"""Fig. 13 (p. 7): the common trajectory of curves 3, 4 and 5 (beta = 0.44487, 0.44490, 0.44488), which
run together from tau = 0 until they part near tau = 4; seeded on its falling side at tau = 3.2, xi = 4,
right of curve 2. See _traj.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (3.2, 4.0), what="Fig. 13, common line of curves 3-5")
