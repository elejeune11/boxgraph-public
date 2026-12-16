"""Fig. 4a (p. 6): the test current 16th from the top after the step to the test potential. See _fig4.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.trace(image, at, 15)
