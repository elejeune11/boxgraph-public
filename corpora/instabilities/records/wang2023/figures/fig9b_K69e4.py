"""Fig. 9(b) (PDF p. 9): the orange circles (K = 6.9 x 10^-4). Reading code in _fig9.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig9", Path(__file__).with_name("_fig9.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_series(image, "b", "fill_orange")
