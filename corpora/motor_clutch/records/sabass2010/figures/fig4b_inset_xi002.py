"""Fig. 4(b) inset, dark blue dashed xi* = 0.02. Shared code and calibration in _fig4b.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig4b", os.path.join(os.path.dirname(__file__), "_fig4b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.inset(image, at, '0.02')
