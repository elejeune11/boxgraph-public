"""Fig. 4 (insert) (p. 16): both curves (contact thresholds 10^-3 and 10^-4) at late times in the insert, taken together. Labels are (approximate px, printed value); see _timecourse.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_timecourse", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_timecourse.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

XLAB = [(1048, 15), (1680, 20)]
YLAB = [(93, 4.0), (546, 3.9), (1007, 3.8)]


def read(image, at):
    return T.read_group(image, at, XLAB, YLAB, 1, pad=100, gap=120, what='both curves (contact thresholds 10^-3 an', ywin=None)
