"""Fig. 2 (insert) (p. 14): the T_fx = 2 pair (merged) at its plateau in the insert: the only group of ink. Labels are (approximate px, printed value); see _timecourse.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_timecourse", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_timecourse.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

XLAB = [(594, 10), (1002, 20), (1413, 30), (1831, 40)]
YLAB = [(527, 2), (976, 1), (1427, 0)]


def read(image, at):
    return T.read_group(image, at, XLAB, YLAB, 1, pad=100, gap=60, what='the T_fx = 2 pair (merged) at its platea', ywin=None)
