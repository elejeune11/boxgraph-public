"""Fig. 6f: experiment AP height (horizontal position) of the red dot. The method is in _dots.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_dots", Path(__file__).with_name("_dots.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, ['40', '80', '120'], ['120', '80', '40'], 'x')
