"""Fig. 2C (PDF p. 2): mean tactic index of single MCF-10A cells in five stiffness bins of the gradient gel: the red points with their SD bars (grey bars are the bins' stiffness ranges, not read)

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
CONFIG = {"ylabels": [-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6], "xlabels": [1, 10, 100], "xdrop": [0, 1, 2, 3], "xlog": True, "color": [237, 28, 36], "outline": 4}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_markers(image, at, CONFIG)
