"""Fig. S5(c): the upper black line, v_stick. Calibration in figS5c.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_figS5c", os.path.join(os.path.dirname(__file__), "figS5c.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, [(500.0, 175.0), (750.0, 230.0)])
