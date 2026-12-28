"""Fig. 10 (p. 14): the open squares (25 mM K), each at its centre; at -40 mV the symbols of the three solutions coincide."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("10_K25", image, at)
