"""Fig. 2(b), blue triangles (xi* = 0.02, N = 50), simulation. Shared code and calibration in _fig2b.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig2b", os.path.join(os.path.dirname(__file__), "_fig2b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.sim(image, at, F.BLUE, 'big')
