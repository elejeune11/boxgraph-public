"""Fig. 10 B: the continuous curve (from sea water minus choline sea water), traced from a seed
near t = 2 msec."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, "B", [(750, 870), (1170, 555), (1590, 435), (2136, 684), (2700, 885), (3300, 1035)])
