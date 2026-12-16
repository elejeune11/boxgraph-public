"""Fig. 2c: the aspiny (green) histogram, bar by bar. The method is in _fig2c.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig2c", Path(__file__).with_name("_fig2c.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, "aspiny")
