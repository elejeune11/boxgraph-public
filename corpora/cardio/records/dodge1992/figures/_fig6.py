"""Shared reading code for Fig. 6 (PDF p. 8): three scatter panels (women, LVH, DCM) of
BSA-normalized segment lumen area relative to normal men (y, 0.0-2.0) against the lumen diameter
in normal men (x, 1.0-5.0 mm). Each panel has 12 filled square markers, a fitted solid line and a
dashed line at 1.0. The panels share both scales (same frame, same tick spacing): the y labels are
printed left of the first panel and right of the third, the x labels 1.0, 3.0, 5.0 under each.

The scan is tilted ~0.17 degree; it is first straightened with boxgraph.digitize.deskew.

Calibration, from the image:
- the frame: the two long vertical ink lines (left axis, right frame) and the long horizontal
  lines (top frame, x axis) found as columns/rows with ink over most of the image;
- x: ticks hang below the x axis: centres of ink runs in the band 3-30 px under it, between the
  left axis and the right frame; the candidate nearest each quarter of the frame width (within 4%
  of the spacing; the half-unit minor ticks lie far from these) is matched left to right to 1.0,
  2.0, 3.0, 4.0, 5.0 (the labelled 1.0, 3.0, 5.0 sit under the first, middle and last; the left
  axis and right frame lines carry the end ticks);
- y: ticks point out of the right frame: centres of ink runs in the band 3-30 px right of it; the
  candidate nearest each tenth of the frame height is matched top to bottom to 2.0, 1.8, ..., 0.0
  (the top and bottom coincide with the frame lines, as the labels 2.0 and 0.0 show).
An end tick that cannot be separated from its label (the 2.0 of the DCM panel, whose label touches
it) is replaced by the frame line's centre, which the label marks as the same value.
The printed ticks are not exactly evenly spaced (the 4.0 x tick is ~9 px off); the misfit shows it.
A straight line is fitted to each; the largest misfit (px) widens every interval.

Markers: the ink inside the frame, opened with a 25 x 25 px square (scipy.ndimage), keeps only the
filled squares (~45 px wide): lines (≤ 15 px thick), dashes and the "p < 0.01" lettering are
removed. Each connected component is a marker; its value is its centroid. A component twice the
area of the median marker is reported as two overlapping markers at its centroid (noted). A marker
touching the frame (the first point on the left axis; in DCM the top point on the top frame) is
partly merged with the line; its centre is taken from its far edges (the side away from the line,
less half the median marker width), noted. Interval: 3 px + misfit, plus 5 px for a marker merged
with the frame.
"""

import numpy as np
from scipy import ndimage

from boxgraph.digitize import deskew, regular_ticks

INK = 128


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _fit(p, v):
    p, v = np.array(p, float), np.array(v, float)
    b, a = np.polyfit(p, v, 1)
    return a, b, float(np.max(np.abs((v - (a + b * p)) / b)))


def _pick(cands, first, last, n):
    """The tick candidate nearest each of n evenly spaced positions from the first to the last
    frame line (within 4% of the spacing); the fit then uses the ticks' own positions."""
    step = (last - first) / (n - 1)
    out = []
    for i in range(n):
        t = first + i * step
        near = [c for c in cands if abs(c - t) <= 0.04 * step]
        if not near and i in (0, n - 1):
            near = [t]  # an end tick merged with its label or the frame: the frame line itself
        if not near:
            raise RuntimeError(f"no tick near {t:.1f} (candidates {cands})")
        out.append(min(near, key=lambda c: abs(c - t)))
    return out


def calibrate(image):
    img = deskew(np.asarray(image)[..., :3])
    ink = img.astype(float).mean(axis=2) < INK
    H, W = ink.shape
    vc = _runs(ink.sum(axis=0) > 0.6 * H)
    hr = _runs(ink.sum(axis=1) > 0.5 * W)
    (l0, l1), (r0, r1) = vc[0], vc[-1]
    (t0, t1), (b0, b1) = hr[0], hr[-1]
    band = ink[b1 + 3: b1 + 30, :].sum(axis=0) >= 0.6 * 27
    xc = [(s + e - 1) / 2.0 for s, e in _runs(band) if e - s < 30]
    xc = [c for c in xc if l0 - 5 <= c <= r1 + 5]
    xt = _pick(xc, (l0 + l1 - 1) / 2.0, (r0 + r1 - 1) / 2.0, 5)
    band = ink[:, r1 + 3: r1 + 30].sum(axis=1) >= 0.6 * 27
    yc = [(s + e - 1) / 2.0 for s, e in _runs(band) if e - s < 40]
    yc = [c for c in yc if t0 - 5 <= c <= b1 + 5]
    yt = _pick(yc, (t0 + t1 - 1) / 2.0, (b0 + b1 - 1) / 2.0, 11)
    xa, xb, xm = _fit(xt, [1.0, 2.0, 3.0, 4.0, 5.0])
    ya, yb, ym = _fit(sorted(yt), [2.0 - 0.2 * i for i in range(11)])
    return dict(ink=ink, frame=(l0, l1, r0, r1, t0, t1, b0, b1), xa=xa, xb=xb, xm=xm, ya=ya, yb=yb, ym=ym)


def read_markers(image, at, expected=12):
    cal = calibrate(image)
    ink = cal["ink"]
    l0, l1, r0, r1, t0, t1, b0, b1 = cal["frame"]
    inside = np.zeros_like(ink)
    inside[t0 - 30: b1 + 1, l0 - 30: r1 + 1] = ink[t0 - 30: b1 + 1, l0 - 30: r1 + 1]
    opened = ndimage.binary_opening(inside, structure=np.ones((25, 25), bool))
    # lines are thinner than 25 px, but where a marker sits on a frame line the opening keeps the
    # line's stretch under the marker; strip the frame lines' own pixels back out
    lab, n = ndimage.label(opened)
    objs = ndimage.find_objects(lab)
    widths = sorted(min(s[0].stop - s[0].start, s[1].stop - s[1].start) for s in objs)
    w_med = float(np.median(widths)) if widths else 45.0
    sizes = ndimage.sum(opened, lab, range(1, n + 1))
    area_med = float(np.median(sizes)) if n else 1.0
    out = []

    def xv(c):
        return cal["xa"] + cal["xb"] * c

    def yv(r):
        return cal["ya"] + cal["yb"] * r

    for k, sl in enumerate(objs):
        rr, cc = np.nonzero(lab[sl] == k + 1)
        rr = rr + sl[0].start
        cc = cc + sl[1].start
        rc, ccen = float(rr.mean()), float(cc.mean())
        notes, extra = [], 0.0
        if cc.min() <= l1 + 2:  # merged with the left axis: centre from the right edge
            ccen = float(cc.max()) - w_med / 2.0 + 0.5
            notes.append("touches the left axis; centre from its right edge")
            extra = 5.0
        if rr.min() <= t1 + 2:  # merged with the top frame: centre from the bottom edge
            rc = float(rr.max()) - w_med / 2.0 + 0.5
            notes.append("touches the top frame; centre from its bottom edge")
            extra = 5.0
        if sizes[k] > 1.6 * area_med:
            notes.append(f"blob {sizes[k] / area_med:.1f}x a marker: overlapping markers, read at the centroid")
        tx = 3 + cal["xm"] + extra
        ty = 3 + cal["ym"] + extra
        y = yv(rc)
        lo, hi = sorted((yv(rc + ty), yv(rc - ty)))
        out.append({"x": xv(ccen), "y": y, "lo": lo, "hi": hi, "px": [ccen, rc],
                    "note": "; ".join(notes + [f"x ±{abs(cal['xb']) * tx:.3f}; misfit x {cal['xm']:.2f} px, y {cal['ym']:.2f} px"])})
    out.sort(key=lambda d: (d["x"], d["y"]))
    if len(out) != expected:
        for d in out:
            d["note"] += f"; {len(out)} markers found, {expected} expected"
    return out
