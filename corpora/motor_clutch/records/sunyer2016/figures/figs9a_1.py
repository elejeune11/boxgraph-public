"""fig. S9A (PDF p. 34): centre-of-mass translation against measured FN fluorescence, coating 1 mg/ml (purple): the circle with its vertical SD bar (horizontal FN bar not read)

Read by `read_markers` in the shared code _kit.py (method and intervals in its docstrings). CONFIG
holds only what the code cannot find by itself: the printed tick labels, matched in order to the tick
marks found, the series colour, and boxes that keep legends and printed labels out. The hash pins
_kit.py: if it changes, re-check this reading and update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "c1ea58f96bf7cc09cf42a1f20d4deba4772a2fd36ff1473388ee0121f2dbeca7"
CONFIG = {"ylabels": [0, 20, 40, 60, 80], "xlabels": [0.4, 0.6, 0.8, 1.0], "xdrop": [0, 1], "outline": 4, "min_area": 200, "box": [520, 650, 3490, 1960], "bar_tol": 50, "color": [170, 120, 180], "bar_color": [60, 20, 80], "tol": 40}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_markers(image, at, CONFIG)
