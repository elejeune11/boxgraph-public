"""Fig. 2: the record labelled Vstep = -25 mV. The method is in _fig2.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig2", Path(__file__).with_name("_fig2.py"))
_fig2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fig2)


def read(image, at):
    return _fig2.read_trace(image, at, trace=2)
