"""Fig. 13 (p. 7): curve 3 (beta = 0.44487), the first tail to turn back up after a shallow dip below
xi = 0, ending under its label near tau = 4.3; seeded at tau = 4.15, xi = 1. See _traj.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (4.15, 1.0), what="Fig. 13, curve 3")
