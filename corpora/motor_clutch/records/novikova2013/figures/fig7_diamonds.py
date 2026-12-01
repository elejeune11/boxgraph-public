"""Fig. 7: the magenta diamonds (0.20, 0.23, 0.27, 0.30 Phi per zone). Code in _fig7.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("novikova2013_fig7", os.path.join(os.path.dirname(__file__), "_fig7.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_series(image, "magenta")
