"""fig. S4E (PDF p. 28): spreading area of isolated cells, six bars (control cells on 1 0-5 kPa, 2 5-15 kPa, 3 20-50 kPa; alpha-catenin siRNA cells on 4 0-5 kPa, 5 5-15 kPa, 6 20-50 kPa) with their SD bars

Read by `read_bars` in the shared code _kit.py (method and intervals in its docstrings). CONFIG
holds only what the code cannot find by itself: the printed tick labels, matched in order to the tick
marks found, the series colour, and boxes that keep legends and printed labels out. The hash pins
_kit.py: if it changes, re-check this reading and update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "c1ea58f96bf7cc09cf42a1f20d4deba4772a2fd36ff1473388ee0121f2dbeca7"
CONFIG = {"ylabels": [0, 500, 1000, 1500, 2000, 2500], "xlabels": None, "color": [[205, 105, 105], [247, 155, 25]], "tol": 45, "top_unc": 10}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_bars(image, at, CONFIG)
