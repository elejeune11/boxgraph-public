"""This reading: SERIES = 0, the filled circles, Dirnagl et al. 1990 (printed 'Dirnagle').
Fig. 4 (p. 6): normalized perfusion against mean arterial pressure, model curves and the
filled symbols of four experimental series, keyed by the legend in the upper left:
filled circle (Dirnagl et al. 1990), upward triangle (MacKenzie et al. 1979), square
(MacKenzie et al. 1976), downward triangle (Harper et al. 1984).

Calibration: the box spans exactly the labelled axis ends (x 0 to 200 mmHg, y 0.0 to
3.0), so its spines are calibration marks; the inward ticks at 50, 100, 150 mmHg and
0.5..2.5 are added as further marks.

Symbols: a morphological opening with a disc wider than any line or letter stroke leaves
only the filled symbols. The four legend symbols (the column of blobs above perfusion 2.0
left of 60 mmHg, in legend order from the top) are the templates. Every other blob is
matched greedily: the template and position with the best intersection-over-union with
the blob is taken (if at least MIN_IOU), its pixels are removed, and the rest of the blob
is matched again, so that two touching symbols are separated. A blob that needs three or
more symbols, or leaves more than 0.3 of a symbol unexplained (symbols drawn over one
another), is left unread: its symbols cannot be told apart. A symbol's value is the centre
of its template's bounding box. The interval covers the calibration misfit, 3 px of
placement (8 px in a blob of touching symbols), and for triangles a sixth of their height
(bounding-box centre against centroid).
"""
import math

import numpy as np
from scipy import ndimage, signal

from boxgraph import digitize as D

SERIES = 0      # legend order: 0 circle, 1 upward triangle, 2 square, 3 downward triangle
MIN_IOU = 0.72
Y_TOP = 3.0


def _groups(idx):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i != cur[-1] + 1):
            out.append((cur[0], cur[-1]))
            cur = []
        if i is not None:
            cur.append(i)
    return out


def _calibrate(image):
    gray = image.astype(float).mean(axis=2)
    d = gray < D.dark_threshold(gray)
    H, W = d.shape
    rowfrac, colfrac = d.mean(axis=1), d.mean(axis=0)
    rows = _groups([r for r in range(H) if rowfrac[r] > 0.45])
    cols = _groups([c for c in range(W) if colfrac[c] > 0.45])
    if len(rows) < 2 or len(cols) < 2:
        raise D.CalibrationError(f"spines found: {len(rows)} rows, {len(cols)} columns")
    top, bot, left, right = rows[0], rows[-1], cols[0], cols[-1]
    mid = lambda g: (g[0] + g[1]) / 2 + 0.5  # noqa: E731
    band = d[bot[0] - 25:bot[0] - 4, :]
    xt = [mid(g) for g in _groups([c for c in range(left[1] + 10, right[0] - 10) if band[:, c].all()])]
    band = d[:, left[1] + 4:left[1] + 25]
    yt = sorted((mid(g) for g in _groups([r for r in range(top[1] + 10, bot[0] - 10) if band[r, :].all()])), reverse=True)
    xmarks = [(mid(left), 0.0), (mid(right), 200.0)]
    if len(xt) == 3:
        xmarks += list(zip(xt, (50.0, 100.0, 150.0)))
    n = int(round(Y_TOP / 0.5)) - 1
    ymarks = [(mid(bot), 0.0), (mid(top), Y_TOP)]
    if len(yt) == n:
        ymarks += list(zip(yt, [0.5 * (i + 1) for i in range(n)]))
    xa, ya = D.Axis("linear", xmarks), D.Axis("linear", ymarks)
    half = (left[1] - left[0] + 1) / 2
    return xa, ya, d, half, (top, bot, left, right)


def _disc(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return xx * xx + yy * yy <= r * r


def _symbols(d, half, box):
    top, bot, left, right = box
    # wider than a line or a letter stroke (about 2 * half); the box spines vanish too,
    # except where a symbol sits on them
    op = ndimage.binary_opening(d, structure=_disc(int(round(2.2 * half))))
    inner = np.zeros_like(op)
    inner[top[0] - 60:bot[1] + 60, left[0] - 60:right[1] + 60] = True
    return op & inner


def _templates(op, xa, ya):
    lab, n = ndimage.label(op)
    objs = ndimage.find_objects(lab)
    leg = []
    for i, sl in enumerate(objs, start=1):
        cy = (sl[0].start + sl[0].stop) / 2
        cx = (sl[1].start + sl[1].stop) / 2
        if ya.to_value(cy) > 2.0 and xa.to_value(cx) < 60:
            leg.append((cy, i, sl))
    leg.sort()
    if len(leg) != 4:
        raise D.CalibrationError(f"{len(leg)} legend symbols found, expected 4")
    temps = [(lab[sl] == i) for _, i, sl in leg]
    return temps, {i for _, i, _ in leg}, lab, objs


def _circle_or_square(Bp, temps, k, r, q):
    """A circle and a square of the same width overlap by pi/4 of the square, so either
    template can win on a blob that touches something else. Decide by the corners: in the
    square's box around the match centre, the four corner pieces outside the inscribed disc
    are all filled for a square, and at least one is empty for a circle."""
    t = temps[k]
    cy, cx = r + t.shape[0] / 2, q + t.shape[1] / 2
    sq = temps[2]
    h, w = sq.shape
    r0, q0 = int(round(cy - h / 2)), int(round(cx - w / 2))
    win = Bp[max(r0, 0):r0 + h, max(q0, 0):q0 + w]
    if win.shape != (h, w):
        return k, r, q
    yy, xx = np.mgrid[0:h, 0:w]
    out = ((yy - (h - 1) / 2) / (h / 2)) ** 2 + ((xx - (w - 1) / 2) / (w / 2)) ** 2 > 1.15
    fills = []
    for qy in (yy < h / 2, yy >= h / 2):
        for qx in (xx < w / 2, xx >= w / 2):
            sel = out & qy & qx
            fills.append(win[sel].mean() if sel.any() else 0.0)
    k2 = 2 if min(fills) > 0.5 else 0
    t2 = temps[k2]
    return k2, int(round(cy - t2.shape[0] / 2)), int(round(cx - t2.shape[1] / 2))


def _match(blob, temps):
    """Greedy decomposition of one blob into template placements:
    [(template index, row, col of the template's top-left, iou)]."""
    B = blob.astype(float)
    out = []
    pad = max(max(t.shape) for t in temps)
    Bp = np.pad(B, pad)
    while Bp.sum() > 0.35 * min(t.sum() for t in temps):
        best = None
        for k, t in enumerate(temps):
            T = t.astype(float)
            c = signal.fftconvolve(Bp, T[::-1, ::-1], mode="valid")
            w = signal.fftconvolve(Bp, np.ones_like(T), mode="valid")
            iou = c / (T.sum() + w - c + 1e-9)
            r, q = np.unravel_index(int(np.argmax(iou)), iou.shape)
            if best is None or iou[r, q] > best[3]:
                best = (k, r, q, float(iou[r, q]))
        if best[3] < MIN_IOU:
            break
        k, r, q, s = best
        if k in (0, 2):
            k, r, q = _circle_or_square(Bp, temps, k, r, q)
        t = temps[k]
        out.append((k, r - pad, q - pad, s))
        region = np.zeros_like(Bp, bool)
        region[r:r + t.shape[0], q:q + t.shape[1]] = ndimage.binary_dilation(t, iterations=3)
        Bp[region] = 0
    return out, float(Bp.sum())


def read(image, at):
    xa, ya, d, half, box = _calibrate(image)
    op = _symbols(d, half, box)
    temps, legend_ids, lab, objs = _templates(op, xa, ya)
    mis = max(xa.residual_px, ya.residual_px, 0.5)
    out = []
    for i, sl in enumerate(objs, start=1):
        if i in legend_ids or sl is None:
            continue
        blob = lab[sl] == i
        if blob.sum() < 0.35 * min(t.sum() for t in temps):
            continue
        found, rest = _match(blob, temps)
        if len(found) >= 3 or rest > 0.3 * min(t.sum() for t in temps):
            # a clump of three or more symbols, or one the templates do not explain:
            # the symbols in it cannot be told apart reliably
            continue
        many = len(found) > 1
        for k, r, q, s in found:
            if k != SERIES:
                continue
            t = temps[k]
            cy = sl[0].start + r + t.shape[0] / 2
            cx = sl[1].start + q + t.shape[1] / 2
            x, y = xa.to_value(cx), ya.to_value(cy)
            tri = t.shape[0] / 6 if k in (1, 3) else 0.0
            e = (mis + (8 if many else 3) + tri) * abs(ya.b)
            out.append({"x": x, "y": y, "lo": y - e, "hi": y + e, "px": [cx, cy],
                        "note": f"template match IoU {s:.2f}" + (f", in a blob of {len(found)} touching symbols" if many else "")})
    out.sort(key=lambda p: p["x"])
    return out
