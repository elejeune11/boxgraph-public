"""Fig. 4c: normalized voltage features of the low-probability sample (magenta bars), with SD error bars; method in _grpbars.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_grpbars", Path(__file__).with_name("_grpbars.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.read_colour(image, at, "magenta")
