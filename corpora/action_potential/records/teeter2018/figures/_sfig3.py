"""SI Fig. 3a, b, right panels (p. 19): the threshold at spike initiation against the time since
the last spike, for the two example cells, during the triple short square pulses: black dots
(measured) and a red exponential fit. Vector graphics.

Calibration, from the image only: the black frame (first and last longest black columns, lowest
long black row, highest long black row); y: the inward ticks on the left frame line matched in
to the inner printed labels, the top and bottom frame lines carry the end labels; x: the inward
ticks on the bottom frame line, the left and right frame lines the end labels. Each inner tick
takes the label of the evenly spaced position it is nearest (a tick hidden under a dot is
skipped). Straight-line fits; misfit kept.

Dots: the black mask inside the frame is opened with a square of 1.2 times the largest inscribed
radius (a dot's), which leaves only the dots; each blob no taller than 1.08 dot diameters D
is one dot (its centroid; interval D/8 plus the misfit).
A taller blob is a vertical stack of overlapping dots at one time: its top and bottom dots are
read (centres D/2 inside its ends, found on the unopened mask along its centre column; interval D/4) and any dots between them are hidden (noted).
A blob wider than 1.15 D (dots overlapping side by side) gives its centre with its full height as
interval. Dots partly covered by the red line or cut by the frame lose their round shape in the
opening and are not read (about five dots in panel a).

Red fit curve: at each requested x, the centre of the red mask's run in that column
(interval: half the drawn width plus the misfit).
"""

from __future__ import annotations

import importlib.util
import os

import numpy as np
from scipy import ndimage

_s = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def calibrate(image, xl, yl):
    blk = L.mask_black(image, 100)
    H, W = blk.shape
    la = L.vaxis(blk, (0, W // 2), pick="first")
    ra = L.vaxis(blk, (W // 2, W), pick="last")
    ba = L.haxis(blk, (H // 2, H), pick="last")
    top = la["rows"][0]
    yin = sorted((r for r, _ in la["in"] if top + 15 < r < ba["r0"] - 15), reverse=True)
    xin = sorted(c for c, _ in ba["up"] if la["c1"] + 15 < c < ra["c0"] - 15)

    def assign(first, last, inner, labels):
        """Frame lines carry the end labels; each inner tick takes the label whose evenly spaced
        position it is nearest (within a tenth of the spacing); a tick hidden by a dot is skipped."""
        step = (last - first) / (len(labels) - 1)
        marks = [(first, float(labels[0])), (last, float(labels[-1]))]
        for t in inner:
            j = (t - first) / step
            if abs(j - round(j)) < 0.1 and 0 < round(j) < len(labels) - 1:
                marks.append((t, float(labels[int(round(j))])))
        if len(marks) < len(labels) - 1:
            raise L.D.CalibrationError(f"too few ticks: {marks}")
        return L.D.Axis("linear", marks)

    y_axis = assign(ba["row"], top + la["width"] / 2, yin, yl)
    x_axis = assign(la["col"], ra["col"], xin, xl)
    box = (la["c1"] + 3, top + 4, ra["c0"] - 3, ba["r0"] - 3)
    return x_axis, y_axis, box


def read_dots(image, xl, yl):
    x_axis, y_axis, box = calibrate(image, xl, yl)
    c0, r0, c1, r1 = box
    m = L.mask_black(image, 100)
    inner = np.zeros_like(m)
    inner[r0 - 20:r1 + 20, c0 - 20:c1 + 20] = True  # dots may straddle the frame
    m &= inner
    rmax = float(ndimage.distance_transform_edt(m).max())
    D = 2 * rmax
    k = max(3, int(1.2 * rmax))
    op = ndimage.binary_opening(m, structure=np.ones((k, k)))
    lab, n = ndimage.label(op)
    mx, my = L.misfit(x_axis), L.misfit(y_axis)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w < 0.6 * D or w > 1.6 * D:
            continue
        cc = (sl[1].start + sl[1].stop - 1) / 2
        if h <= 1.08 * D and w <= 1.15 * D:
            r, c = ndimage.center_of_mass(lab[sl] == i)
            rows = [(r + sl[0].start, D / 8, "single dot")]
            cc = c + sl[1].start
        elif w > 1.15 * D:
            r, c = ndimage.center_of_mass(lab[sl] == i)
            rows = [(r + sl[0].start, h / 2, "overlapping dots side by side: blob centre, interval its full height")]
            cc = c + sl[1].start
        else:
            # the stack's true ends on the unopened mask, along its centre column
            ci = int(round(cc))
            a, b = sl[0].start, sl[0].stop - 1
            while a > 0 and m[a - 1, ci]:
                a -= 1
            while b + 1 < m.shape[0] and m[b + 1, ci]:
                b += 1
            rows = [(a + D / 2 - 0.5, D / 4, "top dot of a vertical stack (dots between hidden)"),
                    (b - D / 2 + 0.5, D / 4, "bottom dot of a vertical stack (dots between hidden)")]
        for r, hr, note in rows:
            x = x_axis.to_value(cc)
            rd = L.reading(x, y_axis, r, hr, cc, note=note)
            rd["x"] = float(x)
            out.append(rd)
    out.sort(key=lambda d: (d["x"], d["y"]))
    return out


def read_fit(image, at, xl, yl):
    x_axis, y_axis, box = calibrate(image, xl, yl)
    c0, r0, c1, r1 = box
    m = L.mask_color(image, (255, 0, 0), 90)
    out = []
    for s in at:
        c = int(round(x_axis.to_pixel(float(s))))
        rr = np.where(m[r0:r1, c])[0]
        if not len(rr):
            out.append({"x": float(s), "y": None, "note": "red curve not drawn at this x"})
            continue
        g = max(L._groups((rr + r0).tolist(), gap=1), key=lambda g: g[1] - g[0])
        out.append(L.reading(float(s), y_axis, (g[0] + g[1]) / 2, (g[1] - g[0] + 1) / 2, c, note="centre of the red line"))
    return out
