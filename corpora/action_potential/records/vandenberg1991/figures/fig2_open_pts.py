"""Fig. 2 (p. 8): the open symbols (rates a, b or g by panel) with their SE bars. See fig2_common."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig2_common", os.path.join(os.path.dirname(__file__), "fig2_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_symbols(image, "open")
