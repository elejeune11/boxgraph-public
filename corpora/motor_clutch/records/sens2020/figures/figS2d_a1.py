"""Fig. S2(d), middle panel: k_off^0 T against alpha_1 bar (dots). x labels 500..3000 from the first
major tick, y labels 40, 30, 20, 10 from the top. Code in figS2d.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_figS2d", os.path.join(os.path.dirname(__file__), "figS2d.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    # the y axis crosses the x axis at about alpha_1 bar = 170, not at 0: only the ticks calibrate x
    return F.read_markers(image, (500.0, 500.0), (40.0, -10.0), x_origin=False)
