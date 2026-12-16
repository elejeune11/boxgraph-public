"""Fig. 9: the smooth curve labelled alpha_h (eqn. 23), markers erased, followed from a seed on
each side of its crossing with beta_h (seeds picked by eye on the crop). See _fig9.py, _g.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig9", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig9.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.curve(image, at, F.CSPEC, [(12, 0.13, 0, 31), (-20, 0.026, -60, -6)])
