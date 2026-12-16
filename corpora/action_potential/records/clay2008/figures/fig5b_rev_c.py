"""Fig. 5(b), third pass: the blue curve labelled revised HH (V_step = -25 mV). The method is in _fig5c.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig5c", Path(__file__).with_name("_fig5c.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_trace(image, at, panel=1, cls="blue")
