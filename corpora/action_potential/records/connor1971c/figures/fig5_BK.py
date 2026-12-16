"""Fig. 5 (p. 12): the line through the open circles, B_K(V, oo) (normalized to equal gbar_K A_K^2
above 0 mV). Below 0 mV it is followed from a seed on its own segment, kept to x < -2 mV; above
0 mV the two lines are one. See _fig45.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig45", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig45.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read5(image, at, [(1377, 1907, -50, -2), (2900, 527, 9, 31), (2300, 780, 2, 9)])
