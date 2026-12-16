"""Fig. 10(a) (PDF p. 10): the orange theory line for eta = 4 x 10^-1. Reading code in _fig10.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig10", Path(__file__).with_name("_fig10.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.theory(image, at, "a", "orange")
