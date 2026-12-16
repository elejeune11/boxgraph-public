"""Fig. 14 (p. 7): curve 1 (beta = 1.01), the outer falling branch that turns up above xi = 0 near
tau = 4.2 and ends under its label; seeded at tau = 3.6, xi = 2.6. See _traj.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (3.6, 2.6), what="Fig. 14, curve 1")
