"""Fig. 7 (p. 11): the open squares (25 mM K), each at its centre; not the symbols that merge at -40 mV."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("7_K25", image, at)
