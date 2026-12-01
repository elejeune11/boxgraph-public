"""Fig. 2B: the gray curve (r_on = 5, alpha_1 bar = 150). Calibration in fig2b.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_fig2b", os.path.join(os.path.dirname(__file__), "fig2b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, F.GRAY_LINE, (150.0, 205.0))
