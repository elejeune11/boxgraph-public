"""Fig. 3 (p. 15): the T_fx = 0.5 pair (catch-bonds, merged) at its plateau: the only group of ink between y = -6.2 and -5.2 (above the curve label, below the insert). Labels are (approximate px, printed value); see _timecourse.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_timecourse", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_timecourse.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

XLAB = [(564, 1), (873, 2), (1184, 3), (1489, 4), (1798, 5), (2109, 6), (2424, 7)]
YLAB = [(527, 0), (944, -1), (1341, -2), (1730, -3), (2124, -4), (2535, -5), (2951, -6)]


def read(image, at):
    return T.read_group(image, at, XLAB, YLAB, -1, pad=60, gap=25, what='the T_fx = 0.5 pair (catch-bonds, merged', ywin=(-6.2, -5.2))
