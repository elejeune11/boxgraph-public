"""Fig. 5 (p. 12): the line through the squares, gbar_K A_K^2(V, oo) in umho. Below 0 mV it is
followed from seeds on its own segments, each kept to its own x range (it runs close to the
B_K line); above 0 mV the two lines are one. See _fig45.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig45", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig45.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read5(image, at, [(693, 2213, -50, -25), (1370, 1650, -25, -2), (2900, 527, 9, 31), (2300, 780, 2, 9)])
