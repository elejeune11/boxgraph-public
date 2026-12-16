"""Fig. 2d (page 6): relative error of Rejection ABC (teal line) with its 95% CI band; method in _f2d.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_f2d", Path(__file__).with_name("_f2d.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_method(image, at, (85, 155, 170))
