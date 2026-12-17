"""Fig. 1(C), main panel: exact variance of the open Na+ fraction (black, drawn over the others) during the spike. Method and settings in _fig1.py (READINGS)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig1", Path(__file__).with_name("_fig1.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_named(image, at, Path(__file__).stem)
