"""Fig. 6 (p. 10): the upper drawn line, on its solid parts between the circles and left of 2 mM."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("6_6827_line", image, at)
