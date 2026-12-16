"""Fig. 7b, left: confusion matrix, clusters (01, 02, 04, 06, 07, 11, 12, 14, 15, 16) predicted from experimental features. The method is in _confusion.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_confusion", Path(__file__).with_name("_confusion.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, 4, 10)
