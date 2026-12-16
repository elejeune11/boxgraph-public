"""Fig. 7 (p. 10): panel b, the Eq. 9 circles nearer the line labelled 4. See _fig7.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.circles_b(image, 0)
