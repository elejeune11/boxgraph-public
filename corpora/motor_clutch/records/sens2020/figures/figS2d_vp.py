"""Fig. S2(d), right panel: k_off^0 T against v_p bar (dots). x labels 20..100 from the first major
tick, y labels 15, 10, 5 from the top. Code in figS2d.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_figS2d", os.path.join(os.path.dirname(__file__), "figS2d.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_markers(image, (20.0, 20.0), (15.0, -5.0))
