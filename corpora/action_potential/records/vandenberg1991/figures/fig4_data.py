"""Fig. 4 (p. 9): the hatched bars (data), left of each x tick. See fig4_common."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig4_common", os.path.join(os.path.dirname(__file__), "fig4_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_panel(image, "data")
