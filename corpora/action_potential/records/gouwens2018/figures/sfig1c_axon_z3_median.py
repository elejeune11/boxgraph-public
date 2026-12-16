"""Supplementary Fig. 1c, right (with axon, z-scale 3x): the solid blue median line. The method is in _si1.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_si1", Path(__file__).with_name("_si1.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, ['0', '5', '10', '15'], 'median')
