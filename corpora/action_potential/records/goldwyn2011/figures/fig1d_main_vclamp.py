"""Fig. 1(D), main panel: voltage clamp conductance noise model variance of the open K+ fraction (green) around the spike. Method in _vclamp1.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_vclamp1", Path(__file__).with_name("_vclamp1.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_named(image, at, Path(__file__).stem)
