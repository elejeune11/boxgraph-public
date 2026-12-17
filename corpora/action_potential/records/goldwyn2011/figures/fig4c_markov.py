"""Fig. 4(C): Na+ open-fraction variance, Markov chain (black, under the red). Method in _fig4.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig4", Path(__file__).with_name("_fig4.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_named(image, at, Path(__file__).stem)
