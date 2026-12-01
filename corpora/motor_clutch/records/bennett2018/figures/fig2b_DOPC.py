"""Fig. 2(B), left histogram (DOPC): every black bar, left to right. Method in _hist.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bennett2018_hist", Path(__file__).with_name("_hist.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)


def read(image, at):
    return H.read_hist(image, [0, 10, 20, 30, 40, 50])
