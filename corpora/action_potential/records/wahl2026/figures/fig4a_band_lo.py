"""Fig. 4(a) (page 8): reading fig4a_band_lo; method in _fig4a.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig4a", Path(__file__).with_name("_fig4a.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_band(image, at, 'lower')
