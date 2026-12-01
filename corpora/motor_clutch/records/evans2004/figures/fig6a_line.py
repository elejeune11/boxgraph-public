"""Supp. Fig. 6A (PDF p. 9): the black dashed regression line, read between the diamonds.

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

X_MARKS = [(1089, 10), (1886, 1000), (2687, 100000)]  # labels 10^1, 10^3, 10^5 (log axis)
Y_MARKS = [(2124, 50), (1314, 100), (508, 150)]


def _cal(P, image):
    return P.calibrate(image, X_MARKS, Y_MARKS, "log10", "linear")


def _light_grey(image):
    """The error bars of this panel are light grey, lighter than the black dashed line."""
    im = image.astype(float)
    m = im.mean(axis=2)
    return (m > 110) & (m < 225) & (im.max(axis=2) - im.min(axis=2) < 28)


def read(image, at):
    P = _shared()
    cal = _cal(P, image)
    # search window 80-160 pN keeps the axis lines and labels out
    return P.read_curve(P.dark_mask(image, 110), cal, at, "black dashed line: line fitted to the dashes", half=60,
                        win=lambda x: (80, 160))
