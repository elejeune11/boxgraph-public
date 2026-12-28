"""Fig. 3 A (p. 6): the circles filled in their lower half along the curve labelled 50, each at its centre."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("3a_K50_bottom", image, at)
