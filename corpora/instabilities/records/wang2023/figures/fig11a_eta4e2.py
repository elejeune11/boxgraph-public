"""Fig. 11(a) (PDF p. 10): the light blue numerical circles for eta = 4 x 10^-2. Reading code in _fig11.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig11", Path(__file__).with_name("_fig11.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.num(image, "a", "lightblue")
