"""Fig. 5A (PDF p. 5): the dotted dark-red b-sLeX lifetime line.
Search windows keep the label sLeX and the red dashed line out.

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

X_MARKS = [(700, 30), (1104, 60), (1510, 90)]
Y_MARKS = [(54, 1), (776, 0.1), (1500, 0.01)]  # log axis


def _cal(P, image):
    return P.calibrate(image, X_MARKS, Y_MARKS, "linear", "log10")


def _win(x):
    return (0.0055, 0.02) if x < 10 else (0.003, 0.0063)


def read(image, at):
    P = _shared()
    cal = _cal(P, image)
    return P.read_curve(P.colour_mask(image, "anyred"), cal, at, "dotted red line: line fitted to the dots", win=_win)
