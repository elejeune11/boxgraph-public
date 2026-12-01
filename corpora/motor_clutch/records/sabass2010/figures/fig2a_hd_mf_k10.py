"""Fig. 2(a) at 800 dpi, black dashed mean-field curve k+* = 10, rising branch and maximum. Shared code and calibration in _fig2a_hd.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig2a_hd", os.path.join(os.path.dirname(__file__), "_fig2a_hd.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, '10')
