"""Fig. 5 (page 9): violins of -log p(xo|m) per ion-channel subtype, each with an inner
dark box (interquartile range), a thin whisker and a white median bar.

Calibration: axis lines and tick marks from the image; the y ticks are matched to the
printed labels 400, 350, 300, 250 (top to bottom); the x ticks sit under the eight
violins, in the order of their tick labels, and are numbered 1 to 8.

On a violin's tick column, each row's dark-grey run (the box, whisker and the violin's
outline share that colour) is measured across. The box is the longest vertical stretch
of rows whose run is 40-150 px wide (the whisker is narrower; where the outline crosses
the column it is a short stretch), bridging the white median bar inside it. Its top row
is the third quartile, its bottom row the first (larger -log p is up); the median is
the centre of the white run inside the box. Intervals: 1.5 px for an edge, the white
bar's half thickness for the median, plus the calibration misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_wahl", Path(__file__).with_name("_wahl.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)


def calibrate(image):
    d = image.max(axis=2) < 60
    xa, ya = W.x_axis(d), W.y_axis(d)
    xt = W.x_ticks(d, xa, max_len=80)
    xax = W.axis_from(xt, list(range(1, len(xt) + 1)))
    yax = W.axis_from(W.y_ticks(d, ya, max_len=80), [400, 350, 300, 250])
    return xax, yax, xa


def _box(image, c, bottom):
    im = image.astype(int)
    grey = (im.max(axis=2) < 80) & (im.max(axis=2) - im.min(axis=2) < 10)
    white = im.min(axis=2) > 220
    ok = np.zeros(bottom, bool)
    for r in range(bottom):
        row = grey[r]
        if not row[c]:
            continue
        left = c
        while left > 0 and row[left - 1]:
            left -= 1
        right = c
        while right < len(row) - 1 and row[right + 1]:
            right += 1
        ok[r] = 40 <= right - left + 1 <= 150
    # bridge the white median bar (and antialiased rows) inside the box
    rows = np.flatnonzero(ok)
    best, cur = None, None
    for r in rows:
        if cur and r - cur[1] <= 20:
            cur[1] = r
        else:
            cur = [r, r]
            if best is None:
                best = cur
        if cur[1] - cur[0] > best[1] - best[0]:
            best = cur
    if best is None:
        return None
    top, bot = best[0], best[1] + 1
    wr = [r for r in range(top, bot) if white[r, c]]
    med = None
    if wr:
        med = (min(wr), max(wr) + 1)
    return top, bot, med


def read(image, at, what):
    xax, yax, xa = calibrate(image)
    mis = W.misfit_value(yax)
    out = []
    for x in at:
        c = int(xax.to_pixel(x))
        b = _box(image, c, xa[0] - 2)
        if b is None or (what == "median" and b[2] is None):
            out.append({"x": x, "y": None, "note": f"{what} not found on the violin's column"})
            continue
        top, bot, med = b
        if what == "median":
            r = (med[0] + med[1]) / 2
            h = (med[1] - med[0]) / 2
            note = "centre of the white median bar"
        elif what == "q3":
            r, h, note = top, 1.5, "top of the inner box (third quartile)"
        else:
            r, h, note = bot, 1.5, "bottom of the inner box (first quartile)"
        y = yax.to_value(r)
        dy = h * abs(yax.b) + mis
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c + 0.5, r], "note": note})
    return out
