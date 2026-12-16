"""Fig. 2 (p. 8): the fitted line belonging to the filled symbols (rate c, d or f). See fig2_common."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig2_common", os.path.join(os.path.dirname(__file__), "fig2_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_line(image, "filled", at)
