"""Fig. 1(B): mean fraction of open K+ channels (green). Method and settings in _fig1.py (READINGS)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig1", Path(__file__).with_name("_fig1.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_named(image, at, Path(__file__).stem)
