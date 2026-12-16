"""Fig. 11 (p. 16): the solid 'Predicted' line, traced right to left from inside the frame."""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("fig11_common", os.path.join(os.path.dirname(__file__), "fig11_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def _runs(col):
    out, start = [], None
    for i, f in enumerate(list(col) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def read(image, at):
    cal = _c.calibrate(image)
    m = cal["m"]
    left, right, top, bottom = cal["box"]
    th = cal["th"]
    r0, r1 = top + th + 60, bottom - th - 60  # stay clear of the frame and its ticks
    # start where the curve leaves the frame top: the rightmost column with a thin run near the top
    traced = {}
    prev = None
    c_start = right - th - 80
    slope = 0.0
    hist = []
    for c in range(c_start, left + th + 5, -1):
        allr = _runs(m[r0:r1, c])
        runs = [(a, b) for a, b in allr if (b - a) < 90]   # the line, even where steep
        thick = [(a, b) for a, b in allr if (b - a) >= 90]  # a marker
        if prev is None:
            if not runs:
                continue
            a, b = min(runs, key=lambda r: r[0])  # topmost: the curve enters from the frame top
            prev = r0 + (a + b) / 2.0
            traced[c] = (prev, (b - a + 1), False)
            hist.append((c, prev))
            continue
        guess = prev + slope
        cands = [(r0 + (a + b) / 2.0, b - a + 1) for a, b in runs]
        cands = [x for x in cands if abs(x[0] - guess) < 60]
        in_marker = any(r0 + a - 30 <= guess <= r0 + b + 30 for a, b in thick)
        if cands and not in_marker:
            y, w = min(cands, key=lambda x: abs(x[0] - guess))
            traced[c] = (y, w, False)
            prev = y
            hist.append((c, y))
            if len(hist) > 30:
                slope = (hist[-1][1] - hist[-30][1]) / 29.0
        else:
            prev = guess
            traced[c] = (prev, None, True)  # inside a marker: bridged along the recent slope
    out = []
    lw = np.median([w for (_, w, b) in traced.values() if w])
    for x in at:
        c = int(round(_c.col_of(cal, x)))
        if c not in traced or traced[c][2]:
            out.append({"x": x, "y": None, "note": "not traced at this column (marker or outside)"})
            continue
        row = traced[c][0]
        y = _c.y_of(cal, row)
        half = abs(_c.y_of(cal, row + lw / 2.0) - y) + cal["y_mis"] + 0.02
        out.append({"x": x, "y": y, "lo": y - half, "hi": y + half, "px": [c, row],
                    "note": f"line width {lw:.0f} px; calibration misfit x {cal['x_mis']:.2f} mV, y {cal['y_mis']:.3f} ms"})
    return out
