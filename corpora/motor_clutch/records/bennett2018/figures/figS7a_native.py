"""SI Fig. S7(A), the blue 'Native' bars: 1 DOPC, 2 DPPC, 3 Glass, with SD bars. Method in _s7a.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_s7a", Path(__file__).with_name("_s7a.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    return S.read_series(image, 240)
