"""Fig. 2(a), simulation markers (diamonds) on the k+* = 30 curve, N = 25, xi* = 1."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig2a", os.path.join(os.path.dirname(__file__), "_fig2a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_markers(image, 2)
