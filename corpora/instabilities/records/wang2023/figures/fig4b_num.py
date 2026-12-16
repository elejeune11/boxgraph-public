"""Fig. 4(b) (PDF p. 7): the dark blue line 'Num'. Reading code in fig4b.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig4b", Path(__file__).with_name("fig4b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_colour(image, at, "blue")
