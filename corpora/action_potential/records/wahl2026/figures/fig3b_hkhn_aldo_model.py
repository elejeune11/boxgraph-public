"""Fig. 3(b) (page 7): reading fig3b_hkhn_aldo_model; method in _fig3b.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig3b", Path(__file__).with_name("_fig3b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_line(image, at, 'aldo')
