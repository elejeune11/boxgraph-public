"""Fig. 13 (p. 7): curve 5 (beta = 0.44488), the solid tail that turns up from near xi = -2, crosses
xi = 0 near tau = 4.6 and ends under its label (not the dashed line, the expected asymptotic waveform);
seeded at tau = 4.8, xi = 0.8. See _traj.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_traj", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_traj.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_curve(image, at, (4.8, 0.8), what="Fig. 13, curve 5 (solid)")
