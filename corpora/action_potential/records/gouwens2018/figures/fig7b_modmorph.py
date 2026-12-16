"""Fig. 7b, right: confusion matrix, clusters predicted from model parameters and morphology. The method is in _confusion.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_confusion", Path(__file__).with_name("_confusion.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, 7, 10)
