"""Fig. 5(b): the magenta (red) curve, the HH (1952d) prediction (V_step = -25 mV). The method is in _fig5.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig5", Path(__file__).with_name("_fig5.py"))
_fig5 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fig5)


def read(image, at):
    return _fig5.read_trace(image, at, panel=1, cls="magenta")
