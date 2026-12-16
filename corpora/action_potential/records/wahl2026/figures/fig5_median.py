"""Fig. 5 (page 9): reading fig5_median; method in _fig5.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig5", Path(__file__).with_name("_fig5.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, 'median')
