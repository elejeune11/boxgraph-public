"""Fig. S2(a): the blue line (k_sigma = 1). Calibration in figS2a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_figS2a", os.path.join(os.path.dirname(__file__), "figS2a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, "blue", (15.0, 270.0))
