"""Fig. 7: the smooth curve labelled beta_m (eqn. 21), markers erased, followed from a seed on
each side of its crossing with alpha_m (seeds picked by eye on the crop). See _fig7.py, _g.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.curve(image, at, F.CSPEC, [(-5, 3.0, -20, -1), (7, 5.9, 1.5, 11), (-60, 0.15, -95, -30)])
