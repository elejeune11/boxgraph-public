"""Fig. 3a (p. 3): the curve on the 9:1 mixture points (Eq. 3 with the legend's parameters),
traced from seeds at about 10, 90, 160 and 230 nM. See _f3a.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f3a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f3a.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, seeds=[(819, 427), (1690, 925), (2480, 1104), (3257, 1282)], thr=200)
