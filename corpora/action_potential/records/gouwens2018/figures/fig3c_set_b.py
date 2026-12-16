"""Fig. 3c: the blue points (set B, both shades), model AP width against experiment AP width. The method is in _scatter.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_scatter", Path(__file__).with_name("_scatter.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, ['0.0', '0.5', '1.0', '1.5', '2.0', '2.5'], ['2.5', '2.0', '1.5', '1.0', '0.5', '0.0'], color='setb', legend=True, ticks=False)
