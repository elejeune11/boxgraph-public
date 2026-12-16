"""Fig. 14 (p. 7): curve 5 (beta = 0.938), the solid tail that turns up from about xi = -2 and crosses
xi = 0 near tau = 5.8 under its label (not the dashed line, the expected asymptotic waveform); seeded at
tau = 5.5, xi = -1.1. See _traj.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (5.5, -1.1), what="Fig. 14, curve 5 (solid)")
