"""Fig. 2(c), the upper black dashed 'approx.' line (k+* = 10). Shared code and calibration in _fig2c.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig2c", os.path.join(os.path.dirname(__file__), "_fig2c.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.approx(image, at, 'upper')
