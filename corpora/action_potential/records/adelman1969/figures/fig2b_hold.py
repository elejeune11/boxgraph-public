"""Fig. 2 B (p. 5): the horizontal line all curves of the panel start from, read between the markers; labelled -60, the holding potential."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("2b_hold", image, at)
