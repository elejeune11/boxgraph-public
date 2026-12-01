"""ed4b_100: Extended Data Fig. 4b, black filled points (100 nm), adhesion length; read by read_markers in _blobs.py (axes by _kit.calibrate; method in their docstrings)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_blobs', Path(__file__).with_name('_blobs.py'))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)

CONFIG = {"ylabels": [0.0, 0.5, 1.0, 1.5, 2.0, 2.5], "xlabels": [1, 10, 100], "xticks_used": 3, "series": {"colour": "black"}}


def read(image, at):
    return _m.read_markers(image, at, CONFIG)
