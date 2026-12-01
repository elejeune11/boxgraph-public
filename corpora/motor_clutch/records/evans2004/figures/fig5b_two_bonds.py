"""Fig. 5B (PDF p. 5): the dashed black curve, the lifetime of two bonds sharing the force.
Read beyond the markers; search windows keep the label 2 bonds and the solid curve out.

Reads with the shared code in _points.py (pinned by its hash). The tick positions given with
the printed labels only set each tick's search window; the ticks are found in the image.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_points.py")
SHARED_SHA256 = "1b14ad2403a477104f3516c2d446bd40369da5b7553ccfd815d073e31e2f1d9b"


def _shared():
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_points.py changed; update SHARED_SHA256 here after checking this reading")
    spec = importlib.util.spec_from_file_location("evans_points", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

X_MARKS = [(704, 30), (1108, 60), (1512, 90)]
Y_MARKS = [(60, 1), (780, 0.1), (1500, 0.01)]  # log axis


def _cal(P, image):
    return P.calibrate(image, X_MARKS, Y_MARKS, "linear", "log10")


WIN = {72: (0.11, 0.26), 76: (0.1, 0.22), 80: (0.085, 0.145), 85: (0.075, 0.135), 90: (0.065, 0.12)}


def read(image, at):
    P = _shared()
    cal = _cal(P, image)
    return P.read_curve(P.dark_mask(image), cal, at, "dashed black curve: line fitted to the dashes",
                        win=lambda x: WIN.get(int(round(x))), half=20)
