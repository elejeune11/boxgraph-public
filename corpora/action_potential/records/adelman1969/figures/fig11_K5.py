"""Fig. 11 (p. 15): the circles at [Ko] = 5 mM, one per line, listed against the potential that labels the line; those for -120 to -80 mV overlap each other and are left out."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("11_K5_points", image, at)
