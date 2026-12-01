"""Fig. 5B (PDF p. 7; jump 0 pN, ramp 210 pN/sec): the force at the top of the slip (high-force)
peak of the model lines, near 60 pN. The solid (two-pathway) and heavy dotted (two-well) lines
overlap there, so the reading is the top of the two together; the squares near the peak cover part
of it, and the interval runs over the hidden columns. The reading's x is the panel's printed ramp rate.

Read by the shared code in _bw.py (see its docstring); the hash pins _bw.py.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_bw.py")
SHARED_SHA256 = "9604f20c07dd690861803c91856ecbe49faf7771bb23cd0f9136c6bd0ac9b1b7"

SPEC = {"kind": "peak", "squares": True, "tick_min": 16, "x": [0, 50, 100, 150, 200], "y": [100, 50, 0],
        "marker": 64, "blank": [[0, 0, 1700, 400]], "seed": [62, 54], "x_range": [45, 80],
        "thick": [2, 60], "gap": 60, "jump": 10, "marker_pad": 4}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_bw.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("pereverzev2005_bw", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
