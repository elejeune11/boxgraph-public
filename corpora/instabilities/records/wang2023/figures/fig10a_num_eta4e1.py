"""Fig. 10(a) (PDF p. 10): the orange numerical circles for eta = 4 x 10^-1. Reading code in _fig10.py.
The bars of this staircase touch one another, so they are read column by column at the t given
in figures.yaml (the middle of each plateau)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig10", Path(__file__).with_name("_fig10.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.num(image, "a", "orange", at)
