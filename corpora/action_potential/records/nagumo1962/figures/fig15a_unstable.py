"""Fig. 15(a) (p. 7): velocity theta of the unstable branch. See _fig15.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig15", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig15.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_branch(image, at, 1.0, "unstable")
