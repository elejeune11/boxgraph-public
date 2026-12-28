"""Fig. 10 (p. 14): the drawn curve for 25 mM K, between its symbols and where it is apart from the others."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("10_K25_curve", image, at)
