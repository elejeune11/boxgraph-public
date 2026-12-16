"""Fig. 10(c) (PDF p. 10): the lightblue theory line for K = 6.9 x 10^-4. Reading code in _fig10.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig10", Path(__file__).with_name("_fig10.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.theory(image, at, "c", "lightblue")
