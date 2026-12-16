"""Fig. 6f: the slate-teal points: model (y) against experiment (x) height of the first AP on the ramp. The method is in _scatter.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_scatter", Path(__file__).with_name("_scatter.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, ['40', '80', '120'], ['120', '80', '40'], color='teal')
