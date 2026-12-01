"""fig. S2E (PDF p. 26): x speed of cells at the soft edge against time: the dark purple line read every 0.5 h (its light SD bars, one per 10 min and overlapping the other series, are not read)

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
CONFIG = {"ylabels": [0.0, 0.2, 0.4, 0.6], "ydrop": [4], "xlabels": [2, 4, 6, 8, 10], "xdrop": [0, 1], "tol": 50, "box": [530, 250, 2800, 1715], "color": [135, 70, 155]}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_curve_at(image, at, CONFIG)
