"""Fig. 7B, Middle (gA = 25, Iapp = ISNIC): the green w nullcline. The method is in _fig7b.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig7b", Path(__file__).with_name("_fig7b.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_curve(image, at)
