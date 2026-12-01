"""Fig. 2 (p. 14): the T_fx = 0.5 pair (open and closed symbols, merged) at its plateau: the only group of ink between y = -7.5 and -6.0 (clear of the insert's labels). Labels are (approximate px, printed value); see _timecourse.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_timecourse", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_timecourse.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

XLAB = [(469, 0.5), (781, 1.0), (1089, 1.5), (1389, 2.0), (1701, 2.5), (2009, 3.0), (2321, 3.5)]
YLAB = [(336, 0), (614, -2), (896, -4), (1181, -6), (1463, -8), (1743, -10)]


def read(image, at):
    return T.read_group(image, at, XLAB, YLAB, 1, pad=60, gap=25, what='the T_fx = 0.5 pair (open and closed sym', ywin=(-7.5, -6.0))
