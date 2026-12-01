"""Fig. S2(d), left panel: 1/(k_off^0 T) against k_sigma bar (dots). x labels 5..30 from the first
major tick, y labels 2.0, 1.5, 1.0, 0.5 from the top. Code in figS2d.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_figS2d", os.path.join(os.path.dirname(__file__), "figS2d.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_markers(image, (5.0, 5.0), (2.0, -0.5))
