"""Fig. 2A: the middle gray line (k_sigma = 5). Calibration in _fig2a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_fig2a", os.path.join(os.path.dirname(__file__), "fig2a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, F.GRAY_LINE, (5.0, 243.0))
