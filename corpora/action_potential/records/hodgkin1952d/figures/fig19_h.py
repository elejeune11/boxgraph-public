"""Fig. 19 lower: the curve h (right scale). See _fig19.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig19", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig19.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.A.ranked(image, at, F.SPEC_H, [(0.2, 1.35, 1), (1.7, 4.5, 2), (5.1, 21, 1)])
