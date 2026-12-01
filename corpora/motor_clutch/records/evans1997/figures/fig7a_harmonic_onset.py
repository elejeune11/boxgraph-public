"""Fig. 7(A) (PDF p. 11): the steep onset of the deep-harmonic-well theory curve (the right-hand curve, near the open circles), read across.

Read by the shared code in _evans.py (frame and inward tick marks found in the image and matched to
the printed labels below: x -10, -5, 0; y 5, 0, -5, -10, -15). The hash pins _evans.py.
Pixel positions (seed, column and row limits) are for the crop at 1200 dpi.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_evans.py")
SHARED_SHA256 = "5c71e61f447bbf0f5e3c58884631db438112b527db2df21c13a37b354cd3b73f"

SPEC = {"x": [-10, -5, 0], "y": [5, 0, -5, -10, -15], "tick_len": [15, 80], "swapped": True, "seed": [2366, 960], "max_run": 30, "max_jump": 10, "k": 30, "win": 24, "max_miss": 30, "r_min": 790, "r_max": 1040}


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_evans.py changed; re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("evans1997_fig", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_curve(image, at, SPEC)
