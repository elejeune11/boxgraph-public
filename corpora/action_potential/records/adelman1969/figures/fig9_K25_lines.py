"""Fig. 9 (p. 14): the drawn straight lines at [Ko] = 25 mM, one value per line, listed against the potential that labels it."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("9_K25_lines", image, at)
