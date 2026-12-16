"""Fig. 5a (p. 7): the time at which the -212 mv trace reaches half its largest current. See _fig5.py for calibration and method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.half_max_time(image, at, 6)
