"""Appendix 1-figure 12(b): maximal summary statistics (z-scored) sampled along the orthogonal path (magenta), the 15 statistics in tick order from T; method in _a12.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_a12", Path(__file__).with_name("_a12.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_panel(image, at, 0, "max", [2, 1, 0, -1, -2], P.MAGENTA, log=False)
