"""Fig. 2e: per-feature errors of the example cell after stage 1 (lavender dots, where not hidden). The method is in _fig2e.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig2e", Path(__file__).with_name("_fig2e.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, 'lavender')
