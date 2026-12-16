"""Fig. 6(a) (PDF p. 8): the dark green right-pointing triangles Theory. Reading code in _fig6a.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig6a", Path(__file__).with_name("_fig6a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_kind(image, "green")
