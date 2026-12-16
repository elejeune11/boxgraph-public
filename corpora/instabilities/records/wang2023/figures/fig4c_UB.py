"""Fig. 4(c) (PDF p. 7): the blue line U_B. Reading code in _fig4c.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig4c", Path(__file__).with_name("_fig4c.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_colour(image, at, "blue")
