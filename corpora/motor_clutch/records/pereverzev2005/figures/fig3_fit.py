"""Fig. 3 (PDF p. 5): the solid line, the fit of Eq. 6 (L-selectin, Table 1 line 1).

Read by the shared code in _bw.py (see its docstring for the method and the
intervals); the hash pins _bw.py. The line is traced from a seed at f = 100 pN; markers are masked.
The x positions avoid the crowded markers below 12 pN and around 20-45 and 65-75 pN.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_bw.py")
SHARED_SHA256 = "9604f20c07dd690861803c91856ecbe49faf7771bb23cd0f9136c6bd0ac9b1b7"

SPEC = {"kind": "curve", "x": [0, 50, 100, 150], "y": [60, 50, 40, 30, 20, 10, 0],
        "marker": 66, "open_frac": 0.18, "blank": [[1000, 60, 1700, 220]],
        "seed": [100, 17], "thick": [3, 40], "steep_ok": True, "gap": 260, "interp_max": 60,
        "marker_pad": 8, "jump": 12}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_bw.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("pereverzev2005_bw", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
