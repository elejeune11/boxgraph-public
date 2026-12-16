"""Fig. 1(e): the orange open triangles (length-weighted average). See _f1e.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_f1e", Path(__file__).with_name("_f1e.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_series(image, "orange")
