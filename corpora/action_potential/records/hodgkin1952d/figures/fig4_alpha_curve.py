"""Fig. 4: the smooth curve of eqn. (12), alpha_n, followed both ways from a seed on it at
V = -60 mV after the markers are erased (_fig4.curve_dp, _r.py). See _fig4.py and _hh.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    # left of the crossing with beta_n from a seed at -60 mV; right of it from a seed at +10 mV
    return F.curve_dp(image, at, [(-60, 0.5, -116, -15), (10, 0.03, -12, 40)])
