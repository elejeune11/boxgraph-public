"""Fig. 2(B): CV of ISIs of the voltage clamp conductance noise model (green points). Method in _fig2.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig2", Path(__file__).with_name("_fig2.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_named(image, at, Path(__file__).stem)
