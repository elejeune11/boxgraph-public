"""Fig. 3 (insert) (p. 15): the T_fx = 2 pair (catch-bonds, merged) at late times in the insert: the only group of ink. Labels are (approximate px, printed value); see _timecourse.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_timecourse", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_timecourse.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

XLAB = [(925, 5), (1485, 10), (2050, 15)]
YLAB = [(100, 0.1), (627, 0.05), (1175, 0.0)]


def read(image, at):
    return T.read_group(image, at, XLAB, YLAB, 1, pad=100, gap=60, what='the T_fx = 2 pair (catch-bonds, merged) ', ywin=None)
