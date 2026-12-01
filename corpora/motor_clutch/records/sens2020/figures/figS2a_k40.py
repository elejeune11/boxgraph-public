"""Fig. S2(a): the red line (k_sigma = 40). Calibration in figS2a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_figS2a", os.path.join(os.path.dirname(__file__), "figS2a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, "red", (15.0, 550.0))
