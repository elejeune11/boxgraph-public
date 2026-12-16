"""Fig. 7: the smooth curve labelled alpha_m (eqn. 20), markers erased, followed from a seed on
each side of its crossing with beta_m (seeds picked by eye on the crop). See _fig7.py, _g.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.curve(image, at, F.CSPEC, [(-80, 5.5, -114, -30), (-10, 0.45, -20, -1), (7, 0.2, 1.5, 12)])
