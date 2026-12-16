"""Fig. 5a (p. 7): the trace after the prepulse to -212 mv, as times at levels of current. See _fig5.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.trace_times(image, at, 6)
