"""Fig. 6c: average training error (horizontal position) of the red dot. The method is in _dots.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_dots", Path(__file__).with_name("_dots.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, ['0', '1', '2', '3'], ['1', '0.75', '0.5', '0.25', '0'], 'x')
