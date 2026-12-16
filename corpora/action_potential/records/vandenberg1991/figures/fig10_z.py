"""Fig. 10 (p. 15), lower left: the line labelled z, the second line from the top at the right
edge of the panel. See fig10_common."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig10_common", os.path.join(os.path.dirname(__file__), "fig10_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_line(image, at, "right", 1)
