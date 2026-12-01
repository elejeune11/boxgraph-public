"""fig. S7C (PDF p. 32): 200 um clusters: the green circles with their black SD bars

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
CONFIG = {"ylabels": [0, 50, 100], "tol": 45, "outline": 5, "min_area": 200, "box": [690, 400, 3710, 1950], "xlabels": [4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100], "xlog": True, "color": [70, 175, 75]}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_markers(image, at, CONFIG)
