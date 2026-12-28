"""Fig. 2 A (p. 5): the solid circles of the curve labelled -100 (mV), each at its centre; not the drawn curve."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("2a_m100", image, at)
