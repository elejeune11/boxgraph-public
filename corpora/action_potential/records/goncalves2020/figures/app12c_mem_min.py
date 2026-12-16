"""Appendix 1-figure 12(c), left: minimal membrane conductances along the high-probability path (purple), each plotted scaled by the factor in its label, the 24 in tick order from 1 x AB-Na; method in _a12.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_a12", Path(__file__).with_name("_a12.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_panel(image, at, 0, "min", [1000, 750, 500, 250, 0], P.PURPLE, log=False)
