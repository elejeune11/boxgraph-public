"""Fig. 6i: the slate-teal points: model rheobase (y) against experiment rheobase (x). The method is in _scatter.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_scatter", Path(__file__).with_name("_scatter.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, ['0', '500', '1000'], ['1000', '750', '500', '250', '0'], color='teal')
