"""Fig. 5 (p. 9): the arrows on the curves for 5 to 100 mM K: the position of each shaft on the time axis, against the [Ko] of its curve."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_plots", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_plots.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def read(image, at):
    return _m.read("5_arrows", image, at)
