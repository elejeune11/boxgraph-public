"""Fig. 14 (p. 7): curve 3 (beta = 0.944), the tail that turns up from about xi = -1, crosses xi = 0 near
tau = 5 and ends under its label; seeded at tau = 5.1, xi = 0.4. See _traj.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (5.1, 0.4), what="Fig. 14, curve 3")
