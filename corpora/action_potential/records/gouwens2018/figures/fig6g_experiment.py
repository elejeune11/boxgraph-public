"""Fig. 6g: the experiment (black markers), pyramidal Nr5a1 cell. The method is in _fig6gh.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig6gh", Path(__file__).with_name("_fig6gh.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, 'g', 'black')
