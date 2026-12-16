"""Fig. 19 lower: the curve g_K (left scale). See _fig19.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig19", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig19.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.A.ranked(image, at, F.SPEC_GK, [(0.6, 1.35, 2), (1.7, 4.5, 1), (5.1, 21, 2)])
