"""Supplementary Fig. 3, panel "Average rate (spikes/s)": the experiment boxes. The method is in _sfig3.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_sfig3", Path(__file__).with_name("_sfig3.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, ["0", "100"])
