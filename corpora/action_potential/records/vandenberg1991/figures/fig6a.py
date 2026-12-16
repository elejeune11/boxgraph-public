"""Fig. 6A (p. 11): mean open time, filled circles; y ticks 0.0 to 0.7 ms in steps of 0.1."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig6_common", os.path.join(os.path.dirname(__file__), "fig6_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_panel(image, 0.1)
