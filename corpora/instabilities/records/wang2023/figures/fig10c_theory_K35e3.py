"""Fig. 10(c) (PDF p. 10): the orange theory line for K = 3.5 x 10^-3. Reading code in _fig10.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig10", Path(__file__).with_name("_fig10.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.theory(image, at, "c", "orange")
