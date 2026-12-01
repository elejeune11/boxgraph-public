"""Fig. 1D (PDF p. 2): filled red triangles, attachment frequency in steady ramp tests.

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

X_MARKS = [(734, 10), (1442, 1000)]  # labels 10^1, 10^3 (log axis)
Y_MARKS = [(1624, 0.2), (1283, 0.4), (935, 0.6), (588, 0.8), (247, 1.0)]


def _cal(P, image):
    return P.calibrate(image, X_MARKS, Y_MARKS, "log10", "linear")


def read(image, at):
    P = _shared()
    cal = _cal(P, image)
    boxes = P.solid_markers(P.colour_mask(image, "red"), 21, 600)  # the dotted curve's dots are thinner
    return [P.point(cal, b, "filled red triangle", bars=False) for b in sorted(boxes, key=lambda b: b[2])]
