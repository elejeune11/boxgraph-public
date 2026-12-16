"""Fig. 4b: the model without the depolarization-block check (red markers). The method is in _fig4b.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig4b", Path(__file__).with_name("_fig4b.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, 'red')
