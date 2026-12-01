"""Fig. 2A: the black line (k_sigma -> 0). Calibration in _fig2a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_fig2a", os.path.join(os.path.dirname(__file__), "fig2a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, "black", (15.0, 262.0))
