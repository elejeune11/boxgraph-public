"""Fig. 4C (PDF p. 4): model prediction of centre-of-mass translation after 10 h against initial cluster offset: the blue line (shallow gradients, 14 kPa/mm), read at each of its error bars

Read by `read_curve_bars` in the shared code _kit.py (method and intervals in its docstrings). CONFIG
holds only what the code cannot find by itself: the printed tick labels, matched in order to the tick
marks found, the series colour, and boxes that keep legends and printed labels out. The hash pins
_kit.py: if it changes, re-check this reading and update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "c1ea58f96bf7cc09cf42a1f20d4deba4772a2fd36ff1473388ee0121f2dbeca7"
CONFIG = {"ylabels": [-20, 0, 20, 40, 60], "box": [180, 350, 2040, 1500], "xlabels": [6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100], "xlog": True, "color": [57, 72, 160]}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_curve_bars(image, at, CONFIG)
