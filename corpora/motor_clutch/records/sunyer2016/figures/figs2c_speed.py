"""fig. S2C (PDF p. 26): cell speed, four bars (1 soft uniform gel, 2 soft edge of gradient gel, 3 stiff edge of gradient gel, 4 stiff uniform gel) with their SD bars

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
CONFIG = {"ylabels": [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], "xlabels": None, "color": [[160, 160, 165], [237, 40, 45], [90, 100, 175], [50, 50, 50]], "tol": 40, "stem": ["dark", [237, 40, 45], [40, 45, 110]]}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_bars(image, at, CONFIG)
