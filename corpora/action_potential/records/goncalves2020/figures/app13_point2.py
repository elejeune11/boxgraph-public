"""Appendix 1-figure 13: log posterior probability along the end of the orthogonal path (pink point 2); method in _a13.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_a13", Path(__file__).with_name("_a13.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_point2(image, at)
