"""Fig. 8 (PDF p. 9): the dark green right-pointing triangles Theory. Reading code in _fig8.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig8", Path(__file__).with_name("_fig8.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "green")
