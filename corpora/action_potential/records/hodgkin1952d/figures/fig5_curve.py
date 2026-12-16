"""Fig. 5: the smooth curve of eqn. (9), followed both ways from a seed at V = +20 mV after the
markers are erased. See _fig5.py, _g.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.G.curve(image, at, F.SPEC, [(20, 0.09, -45, 60), (-112, 0.975, -116, -45)])
