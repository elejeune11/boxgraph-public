"""Fig. 4, left (PDF p. 6): the thick solid line, the dimeric bond by Eqs. A7 and 18.

Read by the shared code in _bw.py (see its docstring); the hash pins _bw.py. Traced in two
segments: the peak (seed at its top) and the falling side (seed at 30 pN); the rising side lies
among the filled markers and is not read.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_bw.py")
SHARED_SHA256 = "9604f20c07dd690861803c91856ecbe49faf7771bb23cd0f9136c6bd0ac9b1b7"

SPEC = {"kind": "curve", "x": [0, 20, 40, 60, 80], "y": [1.2, 0.9, 0.6, 0.3, 0],
        "marker": 56, "open_frac": 0.18, "blank": [[800, 0, 1350, 160]],
        "thick": [2, 30], "steep_ok": True, "gap": 200, "interp_max": 60, "marker_pad": 8, "jump": 10,
        "segments": [{"seed": [30, 0.92], "x_range": [26, 80]}, {"seed": [23.5, 1.13], "x_range": [19, 26]}]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_bw.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("pereverzev2005_bw", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
