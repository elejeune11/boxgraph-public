"""Shared reading code for the six panels of Fig. 3 of vogel2005 (PDF p. 6).

Each panel is a scanned raster image, rendered at 1200 dpi. It has a bottom time axis (ticks
below it, labelled 0, 2, ..., 14 s) and a broken left axis: an upper segment for the left ventricular
intensities (solid triangles; ticks labelled 2 ... 8, or 2 ... 12 in the inferior basal panel) and a
lower segment for the myocardial intensities (solid circles and the fitted solid line; ticks labelled
0 and 1). Everything below comes from the image; the only numbers typed in are the printed tick labels.

Calibration
  ink       gray < 128.
  x axis    the row group, in the lower half, with the longest horizontal ink run; ticks are the
            columns with an ink run hanging below it of at least half the longest such run, matched
            left to right to 0, 2, ..., 14. Straight-line fit, misfit reported.
  y axis    the leftmost column group whose ink forms long vertical runs; its runs are the two axis
            segments (the gap between them is the axis break). Ticks are rows with ink standing left of
            the axis, inside each segment; matched bottom to top to the segment's labels. The lower
            segment has only the two ticks 0 and 1, so its calibration has no misfit check: one pixel
            of tick position is added to every interval instead.
Markers
  ink right of the y axis and above the x axis, opened with a disk of 18 px (well under the marker
  size of about 70 px, well over the strokes of text, dashed and dotted lines and the fit line, about
  12-15 px), leaves the markers. Blobs whose centre lies in the lower segment's rows are circles,
  those in the upper segment's rows triangles. Circles are placed in fused blobs by greedy disk
  placement as in _scatter.py. A triangle's value is the centre of its bounding box (the plotting
  symbol is centred on its value): its top edge is that of the opened blob, and its height the blob
  height plus the tip the opening cut off (the median, over the panel's triangles, of how far ink
  continues below the blob in its centre column). Its interval is a quarter of the triangle height
  (which also covers centroid against box centre) plus the misfit.
Fit line
  in the column of each requested time, ink runs in the lower segment no thicker than 30 px, more
  than 4 px away from any marker, and off the rows of the dashed plateau line (rows with ink across
  more than a third of the width in dashes) are candidates; exactly one must remain, else no value.
"""

import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage


def _sc():
    spec = importlib.util.spec_from_file_location("vogel2005_scatter", Path(__file__).with_name("_scatter.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SC = _sc()
X_LABELS = [0, 2, 4, 6, 8, 10, 12, 14]
LOW_LABELS = [0, 1]


def calibrate(image, up_labels):
    d = SC.ink(image)
    H, W = d.shape
    rl = np.array([SC.longest_run(d[r]) for r in range(H)])
    rl[: H // 2] = 0
    xr = SC.groups(np.flatnonzero(rl >= 0.9 * rl.max()))[-1]
    # y axis: leftmost column group with long vertical runs above the x axis
    above = d[: xr[0] - 2]
    cl = np.array([SC.longest_run(above[:, c]) for c in range(W)])
    cl[W // 2:] = 0
    yc = SC.groups(np.flatnonzero(cl >= 0.6 * cl.max()))[0]
    col = above[:, yc].any(axis=1)
    segs = [g for g in SC.groups(np.flatnonzero(col)) if len(g) > 0.1 * H]
    if len(segs) != 2:
        raise ValueError(f"expected two y axis segments, found {len(segs)}")
    upper, lower = segs[0], segs[1]
    xt = SC.x_ticks(d, xr, yc, lim=80)
    xa, xb, xm = SC.fit(xt, X_LABELS, "x axis")
    left = np.array([SC.run(d[r, : yc[0]][::-1]) for r in range(H)])
    left = np.minimum(left, 80)
    lo_r = [r for r in range(lower[0] - 5, lower[-1] + 6)]
    up_r = [r for r in range(upper[0] - 5, upper[-1] + 6)]

    def ticks(rows, labels, what):
        v = np.zeros(H)
        v[rows] = left[rows]
        big = v >= 0.5 * v.max()
        t = sorted([float(np.mean(g)) + 0.5 for g in SC.groups(np.flatnonzero(big))], reverse=True)
        return SC.fit(t, labels, what)

    ua, ub, um = ticks(up_r, up_labels, "upper y segment")
    la, lb, lm = ticks(lo_r, LOW_LABELS, "lower y segment")
    lm = max(lm, 1.0)
    return {"d": d, "xr": xr, "yc": yc, "upper": upper, "lower": lower, "x": (xa, xb, xm),
            "yu": (ua, ub, um), "yl": (la, lb, lm)}


def _markers(cal):
    d = cal["d"].copy()
    xr = cal["xr"]
    # erase the x axis line except in columns where ink touches it from above and from below
    # (a marker sitting on the axis), so that such a marker stays whole; ticks and tick labels
    # below the axis are thinner than the opening disk and vanish with the opening
    a0, a1 = xr[0], xr[-1] + 1
    through = d[a0 - 3, :] & d[min(a1 + 2, d.shape[0] - 1), :]
    d[a0:a1, ~through] = False
    box = np.zeros_like(d)
    box[:, cal["yc"][-1] + 6:] = True
    d &= box
    m = ndimage.binary_opening(d, structure=SC.disk(18))
    return m


def _midline_of_break(cal):
    return (cal["upper"][-1] + cal["lower"][0]) / 2.0


def circles(image, up_labels, tmin, tmax):
    cal = calibrate(image, up_labels)
    m = _markers(cal)
    mid = _midline_of_break(cal)
    lab, n = ndimage.label(m)
    keep = np.zeros_like(m)
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        rc = (s[0].start + s[0].stop) / 2.0
        if rc > mid:
            keep |= lab == k
    dm = SC.marker_diameter(keep)
    pts = SC.place(keep, dm)
    cal2 = {"x": cal["x"], "y": cal["yl"]}
    res = SC.to_points(pts, dm, cal2, extra="; lower segment calibrated from its two ticks 0 and 1")
    return [p for p in res if tmin <= p["x"] <= tmax]


def triangles(image, up_labels):
    cal = calibrate(image, up_labels)
    m = _markers(cal)
    mid = _midline_of_break(cal)
    ua, ub, um = cal["yu"]
    xa, xb, xm = cal["x"]
    lab, n = ndimage.label(m)
    sizes = []
    blobs = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        rc = (s[0].start + s[0].stop) / 2.0
        if rc < mid:
            h = s[0].stop - s[0].start
            w = s[1].stop - s[1].start
            blobs.append((s, h, w))
            sizes.append(h)
    hm = float(np.median(sizes))
    # the opening cuts off the downward tip: measure, in the unopened ink, how far ink continues below
    # each blob in its centre column, and use the median over the triangles as the tip length
    d = cal["d"]
    ext = []
    for s, h, w in blobs:
        c = int((s[1].start + s[1].stop) / 2)
        ext.append(SC.run(d[s[0].stop:, c]))
    tip = float(np.median(ext)) if ext else 0.0
    hm = hm + tip
    out = []
    for s, h, w in blobs:
        if h + tip < 0.6 * hm:
            continue
        h = h + tip
        row = s[0].start + h / 2.0
        colc = (s[1].start + s[1].stop) / 2.0
        n_in = max(1, int(round(w / (1.0 * hm))))
        note = "lone triangle" if n_in == 1 else f"blob {w} px wide, {n_in} triangles side by side"
        cols = [s[1].start + (i + 0.5) * w / n_in for i in range(n_in)] if n_in > 1 else [colc]
        if h > 1.4 * hm:
            out.append({"x": float(xa + xb * colc), "y": None, "note": f"blob {h} px tall: triangles stacked, not read"})
            continue
        for c in cols:
            hy = hm / 4.0 + um
            ylo, yhi = sorted([ua + ub * (row + hy), ua + ub * (row - hy)])
            out.append({"x": float(xa + xb * c), "y": float(ua + ub * row), "lo": float(ylo), "hi": float(yhi),
                        "px": [float(c), float(row)], "px_lo": float(row - hy), "px_hi": float(row + hy),
                        "note": f"{note}; triangle {hm:.0f} px tall; misfit x {xm:.1f} px, y {um:.1f} px"})
    out.sort(key=lambda p: p["x"])
    return out


def fit_line(image, up_labels, at):
    cal = calibrate(image, up_labels)
    d = cal["d"]
    H, W = d.shape
    m = _markers(cal)
    near = ndimage.binary_dilation(m, iterations=4)
    xa, xb, xm = cal["x"]
    la, lb, lm = cal["yl"]
    lower = cal["lower"]
    r0, r1 = lower[0], cal["xr"][0] - 3
    # dashed plateau line A: the lowest band of rows (13 rows thick) with ink in more than a third of
    # the columns, in more than 8 separate dashes; the fit line lies below it
    plot = d[:, cal["yc"][-1] + 6:]
    band = ndimage.maximum_filter1d(plot.astype(np.uint8), size=13, axis=0).astype(bool)
    def dashes(r):
        return sum(1 for g in SC.groups(np.flatnonzero(band[r])) if 80 <= len(g) <= 200)

    dash_rows = [r for r in range(r0, r1) if dashes(r) >= 8]
    if not dash_rows:
        raise ValueError("dashed plateau line not found in the lower segment")
    r0 = SC.groups(dash_rows)[0][-1] + 4
    out = []
    for x in at:
        col = (x - xa) / xb
        c = int(round(col))
        rows = np.flatnonzero(d[r0:r1, c]) + r0
        runs = [g for g in SC.groups(rows) if 5 <= len(g) <= 30 and not near[g, c].any()]
        if len(runs) != 1:
            out.append({"x": x, "y": None, "note": f"{len(runs)} thin ink runs free of markers and of the dashed line in this column"})
            continue
        g = runs[0]
        row = (g[0] + g[-1]) / 2.0 + 0.5
        hy = len(g) / 2.0 + lm
        ylo, yhi = sorted([la + lb * (row + hy), la + lb * (row - hy)])
        out.append({"x": x, "y": float(la + lb * row), "lo": float(ylo), "hi": float(yhi), "px": [float(col), float(row)],
                    "px_lo": float(row - hy), "px_hi": float(row + hy),
                    "note": f"line {len(g)} px thick; lower segment from its two ticks; misfit x {xm:.1f} px"})
    return out
