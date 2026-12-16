"""Supplementary Fig. 5a: transgenic classes, trained on experimental features, tested on model features. The method is in _confusion.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_confusion", Path(__file__).with_name("_confusion.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, 0, 4, nmaps=2)
