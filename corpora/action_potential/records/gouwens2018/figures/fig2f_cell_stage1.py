"""Fig. 2f: the purple stage-1 trajectory of the example cell. The method is in _fig2f.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig2f", Path(__file__).with_name("_fig2f.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, "purple")
