"""Fig. G-3 (page 30): reading figG3c_tau; method in _figG3.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_figG3", Path(__file__).with_name("_figG3.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_threshold(image, at)
