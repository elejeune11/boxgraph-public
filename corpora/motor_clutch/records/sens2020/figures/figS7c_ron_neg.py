"""Fig. S7(c), bottom (against r_on) panel: the dots below v_front = 0 (sticking waves by the Fig. 5 caption's sign convention). Code in figS7c.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_figS7c", os.path.join(os.path.dirname(__file__), "figS7c.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_panel(image, 20.0, 20.0, -1)
