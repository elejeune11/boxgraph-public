"""Fig. 7 (p. 10): panel a, the Eq. 7 circles on the line labelled 15. See _fig7.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.circles_a(image, 3)
