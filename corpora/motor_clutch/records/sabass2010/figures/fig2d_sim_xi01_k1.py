"""Fig. 2(d), green asterisks (xi* = 0.1, k+* = 1), simulation. Shared code and calibration in _fig2d.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig2d", os.path.join(os.path.dirname(__file__), "_fig2d.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.sim(image, at, F.GREEN, 'star')
