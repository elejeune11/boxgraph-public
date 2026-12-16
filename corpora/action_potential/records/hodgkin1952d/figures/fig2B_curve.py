"""Fig. 2 B: the smooth curve of eqn. (11), the top curve run in each column, on B's time bar.
See _fig2.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.A.ranked(image, at, F.SPEC_B, [(0.0, 5.5, 1)])
