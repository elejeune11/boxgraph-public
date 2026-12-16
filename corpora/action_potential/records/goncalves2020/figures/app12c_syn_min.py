"""Appendix 1-figure 12(c), right: minimal synaptic conductances along the high-probability path (purple), the 7 synapses in tick order AB-LP, PD-LP, AB-PY, PD-PY, LP-PD, LP-PY, PY-LP; method in _a12.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_a12", Path(__file__).with_name("_a12.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_panel(image, at, 0, "min", [1e2, 1e0, 1e-2], P.PURPLE, log=True)
