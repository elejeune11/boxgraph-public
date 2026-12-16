"""Fig. 3a (p. 5): the test current 10th from the left, as times at levels of current. See _fig3.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.trace_times(image, at, 9, 10)
