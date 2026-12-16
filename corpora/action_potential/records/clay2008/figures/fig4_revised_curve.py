"""Fig. 4: the upper drawn curve, labelled 'n_oo^4(V) revised'. The method is in _fig4c.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig4c", Path(__file__).with_name("_fig4c.py"))
_fig4c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fig4c)


def read(image, at):
    return _fig4c.read_curve(image, at, which="revised")
