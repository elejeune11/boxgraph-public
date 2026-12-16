"""Fig. 13 (p. 17): the summed inactivated probability I_tot (dash-dot-dot line) in one panel.
See fig13_common."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig13_common", os.path.join(os.path.dirname(__file__), "fig13_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_itot(image, at)
