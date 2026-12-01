"""Fig. 5B (PDF p. 5): open red squares, mean lifetimes of neutrophil tethers (data of ref. 8).
The legend's square (below 0.1 sec) is left out.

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


def read(image, at):
    P = _shared()
    cal = _cal(P, image)
    dark = P.dark_mask(image)
    # squares are broken by the black error bars inside them: a 25-px closing rejoins a square;
    # squares that touch each other merge and fall outside the size range (left out)
    boxes = P.outline_markers(P.colour_mask(image, "anyred"), 75, 105, close=25)
    pts = [P.point(cal, b, "open red square", dark) for b in sorted(boxes, key=lambda b: b[2])]
    return [p for p in pts if p["y"] > 0.1]
