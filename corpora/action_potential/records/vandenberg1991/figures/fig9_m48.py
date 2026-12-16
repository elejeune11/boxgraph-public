"""Fig. 9 (p. 13), -48 mV panel (bottom): hatched bars and SD error bars. See fig9_common."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig9_common", os.path.join(os.path.dirname(__file__), "fig9_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_panel(image, 2)
