"""fig. S1C (PDF p. 25): rigidity profile (right axis, kPa): the red points with their SD bars; the last point (about 2.3 mm) lies under the green bars and is not read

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
CONFIG = {"ylabels": [0, 50, 100, 150], "ycols": [1900, 2300], "yside": "right", "xlabels": [1.0, 1.5, 2.0, 2.5], "xdrop": [4, 5], "xskip_axis": False, "color": [237, 28, 36], "box": [520, 60, 2050, 1720], "exclude": [[1600, 1180, 2050, 1480]], "close": 10}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_blobs(image, at, CONFIG)
