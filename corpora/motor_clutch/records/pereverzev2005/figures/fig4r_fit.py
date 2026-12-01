"""Fig. 4, right (PDF p. 6): the solid line, Eq. 6 with Table 1 line 2.

Read by the shared code in _bw.py (see its docstring); the hash pins _bw.py. Traced in two
segments: the peak and the falling tail; the rising side lies among crowded markers. The axes'
zero ticks are covered by the marker at the origin, so the calibration uses the other ticks.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_bw.py")
SHARED_SHA256 = "9604f20c07dd690861803c91856ecbe49faf7771bb23cd0f9136c6bd0ac9b1b7"

SPEC = {"kind": "curve", "x": [10, 20, 30, 40], "y": [0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1],
        "marker": 56, "open_frac": 0.18, "blank": [[700, 0, 1700, 160]],
        "thick": [2, 30], "steep_ok": True, "gap": 200, "interp_max": 60, "marker_pad": 8, "jump": 10,
        "segments": [{"seed": [11.7, 0.755], "x_range": [9, 15]}, {"seed": [30, 0.10], "x_range": [18, 40]}]}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_bw.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("pereverzev2005_bw", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
