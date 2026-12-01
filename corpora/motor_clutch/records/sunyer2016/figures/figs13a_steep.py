"""fig. S13A (PDF p. 38): steep gel (57 kPa/mm): the red points with their SD bars

Read by `read_blobs` in the shared code _kit.py (method and intervals in its docstrings). CONFIG
holds only what the code cannot find by itself: the printed tick labels, matched in order to the tick
marks found, the series colour, and boxes that keep legends and printed labels out. The hash pins
_kit.py: if it changes, re-check this reading and update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "c1ea58f96bf7cc09cf42a1f20d4deba4772a2fd36ff1473388ee0121f2dbeca7"
CONFIG = {"ylabels": [50, 100, 150], "xlabels": [1.0, 1.5, 2.0, 2.5], "tol": 60, "radius": 49, "color": [235, 30, 40], "box": [700, 60, 3220, 2502], "exclude": [[2300, 1780, 2950, 2010]], "depth": 0.65}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_blobs(image, at, CONFIG)
