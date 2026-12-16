"""Fig. 10 D: the continuous curve (the curve of Fig. 4 D), traced from a seed near
t = 1.5 msec."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, "D", [(5160, 705), (5400, 405), (5610, 366), (6192, 645), (6600, 804)])
