"""Fig. 6B (p. 11): mean closed time, filled circles; y ticks 0.0 to 5.0 ms in steps of 1.0."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig6_common", os.path.join(os.path.dirname(__file__), "fig6_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_panel(image, 1.0)
