"""Fig. G-3(a) (page 30): reading figG3a_t14; method in _figG3a.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_figG3a", Path(__file__).with_name("_figG3a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_row(image, at, 14)
