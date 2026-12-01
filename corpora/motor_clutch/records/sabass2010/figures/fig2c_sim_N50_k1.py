"""Fig. 2(c), magenta asterisks (N = 50, k+* = 1), simulation. Shared code and calibration in _fig2c.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig2c", os.path.join(os.path.dirname(__file__), "_fig2c.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.sim(image, at, F.MAGENTA, 'star')
