"""Fig. 5B (PDF p. 5): the solid black curve, the lifetime of one bond from the two-pathway fit.
Search windows (in lifetime) keep the dashed two-bond curve, the markers and their error bars out.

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


WIN = {2: (0.1, 0.2), 45: (0.1, 0.25), 55: (0.06, 0.15), 60: (0.045, 0.11), 70: (0.026, 0.07),
       80: (0.015, 0.04), 90: (0.009, 0.025), 98: (0.006, 0.016)}


def read(image, at):
    P = _shared()
    cal = _cal(P, image)
    return P.read_curve(P.dark_mask(image), cal, at, "solid black curve", win=lambda x: WIN.get(int(round(x))), half=20)
