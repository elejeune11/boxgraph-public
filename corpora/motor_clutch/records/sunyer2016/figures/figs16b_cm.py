"""fig. S16B (PDF p. 42): model example: centre of mass distance (bottom black line) against time

Read by `read_curve_at` in the shared code _kit.py (method and intervals in its docstrings). CONFIG
holds only what the code cannot find by itself: the printed tick labels, matched in order to the tick
marks found, the series colour, and boxes that keep legends and printed labels out. The hash pins
_kit.py: if it changes, re-check this reading and update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "c1ea58f96bf7cc09cf42a1f20d4deba4772a2fd36ff1473388ee0121f2dbeca7"
CONFIG = {"ylabels": [0, 100, 200, 300], "xlabels": [5, 10], "xdrop": [0, 1], "color": "dark", "tol": 60, "box": [530, 250, 2070, 1600], "exclude": [[980, 540, 1430, 650], [1420, 1090, 1890, 1210], [1230, 1480, 1900, 1590]], "rank": 2}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_curve_at(image, at, CONFIG)
