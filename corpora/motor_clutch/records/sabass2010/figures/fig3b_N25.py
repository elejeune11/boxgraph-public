"""Fig. 3(b), the green solid border of the 'jump' regime (N = 25). Shared code and calibration in _fig3b.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig3b", os.path.join(os.path.dirname(__file__), "_fig3b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, F.GREEN)
