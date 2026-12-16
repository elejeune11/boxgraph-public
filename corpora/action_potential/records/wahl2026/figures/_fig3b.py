"""Fig. 3(b) (page 7): kidney data points with error bars and posterior-predictive lines,
one panel per diet group; each panel is rendered as its own crop.

Calibration: the panel's axis lines and tick marks are found in the image; the x ticks
are matched to the labels 0, 100, 200, 300 printed under the panel's column (the top
panels share the x axis of the panel below them) and the y ticks to 5 and 0 (top to
bottom; the 0 tick is level with the x axis line).

Colours: aldosterone is drawn in navy (circles), potassium in light blue (squares), each
with semi-transparent error bars with caps and a line of the model's prediction.
A colour family mask (navy: blue channel well above equal red and green; light blue:
blue saturated, green between 120 and 200) holds markers, bars and line together.

Data points: the error bars are capped, and a cap is the only part of the figure that
is a short horizontal segment centred on the point's column and wider than the marker.
On the point's column, every row whose family run (the run of the mask through the
column) is centred on the column (within 8 px) and has the cap width (the widest such
width found in the panel, within 12%) is a cap row; neighbouring cap rows form a cap.
The bar's ends are the two caps farthest apart that the column connects through the
mask (the stem), and the point's value is their midpoint (a bar of SD or SEM is
symmetric on a linear axis). The interval is half a cap's thickness plus the misfit.

Model lines: on a column, the line is the family run whose horizontal extent is wider
than three cap widths (a line, not a marker, a cap or a stem); its centre is the value.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_wahl", Path(__file__).with_name("_wahl.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)


def family(image, which):
    im = image.astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    if which == "aldo":
        return (b > 120) & (r < 120) & (abs(r - g) < 12) & (b - r > 70)
    return (b > 225) & (r < 150) & (g > 115) & (g < 205) & (g - r > 50)


def calibrate(image):
    d = image.max(axis=2) < 60  # black ink
    xa, ya = W.x_axis(d), W.y_axis(d)
    xax = W.axis_from(W.x_ticks(d, xa, max_len=100), [0, 100, 200, 300])
    yt = W.y_ticks(d, ya, max_len=100)
    yax = W.axis_from(yt[-2:] if len(yt) > 2 else yt, [5, 0])
    return xax, yax, xa


def _run_through(row, c, slack=4):
    """(left, right) of the True run of `row` through column c (or within `slack` of it)."""
    for cc in [c] + [c + k for k in range(1, slack + 1)] + [c - k for k in range(1, slack + 1)]:
        if 0 <= cc < len(row) and row[cc]:
            left = cc
            while left > 0 and row[left - 1]:
                left -= 1
            right = cc
            while right < len(row) - 1 and row[right + 1]:
                right += 1
            return left, right + 1
    return None


def _cap_width(m, xax, at, top, bottom):
    widths = []
    for x in at:
        c = int(xax.to_pixel(x))
        for r in range(top, bottom):
            run = _run_through(m[r], c, 0)
            if run and abs((run[0] + run[1]) / 2 - c) < 8:
                widths.append(run[1] - run[0])
    widths = np.array(widths)
    widths = widths[widths < 400]
    # caps are the widest centred segments; take the upper end of the distribution
    return float(np.percentile(widths, 97))


def read_points(image, at, which):
    xax, yax, xa = calibrate(image)
    m = family(image, which)
    top, bottom = 0, xa[0] - 2
    capw = _cap_width(m, xax, at, top, bottom)
    mis = W.misfit_value(yax)
    out = []
    for x in at:
        c = int(xax.to_pixel(x))
        cap_rows = []
        for r in range(top, bottom):
            run = _run_through(m[r], c, 0)
            if run and abs((run[0] + run[1]) / 2 - c) < 8 and abs((run[1] - run[0]) - capw) <= 0.12 * capw:
                cap_rows.append(r)
        caps = []
        for r in cap_rows:
            if caps and r <= caps[-1][1] + 2:
                caps[-1][1] = r
            else:
                caps.append([r, r])
        caps = [cp for cp in caps if cp[1] - cp[0] < 60]
        # pairs of caps connected through the column
        # the stem may pass under the other variable's marker or line: those pixels connect too
        im = image.astype(int)
        col = ((im[..., 2] > 120) & (im[..., 2] - im[..., 0] > 50))[:, c]  # any blue ink, blends included
        best = None
        for i in range(len(caps)):
            for j in range(i + 1, len(caps)):
                a, b = caps[i], caps[j]
                if col[a[0]: b[1] + 1].all() and (best is None or b[1] - a[0] > best[1][1] - best[0][0]):
                    best = (a, b)
        if best is None:
            out.append(_disk(image, m, which, c, x, capw, yax, mis, len(caps)))
            continue
        a, b = best
        r_hi, r_lo = (a[0] + a[1] + 1) / 2, (b[0] + b[1] + 1) / 2
        r = (r_hi + r_lo) / 2
        y = yax.to_value(r)
        th = max(a[1] - a[0] + 1, b[1] - b[0] + 1) / 2
        dy = th * abs(yax.b) + mis
        hi_v, lo_v = yax.to_value(r_hi), yax.to_value(r_lo)
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c + 0.5, r],
                    "bar_hi": hi_v, "bar_lo": lo_v,
                    "bar_hi_outer": yax.to_value(a[0]) + mis, "bar_lo_outer": yax.to_value(b[1] + 1) - mis,
                    "px_lo": a[0], "px_hi": b[1] + 1,
                    "note": f"midpoint of the capped error bar (cap width {capw:.0f} px)"})
    return out


def _disk(image, m, which, c, x, capw, yax, mis, ncaps):
    """Fallback when a cap is hidden (under the other variable's markers or the line):
    the marker itself. A disk of radius 0.36 cap widths (inside both the circle and the
    square markers) is slid along the point's column; pixels of the other colour family
    and black ink are ignored (they may lie on top), paper counts against. The centre
    is the row where the disk holds the most of this family with no more than 5% paper;
    the interval spans the rows within 2% of the disk's area of that best count."""
    from scipy.ndimage import correlate1d

    other = family(image, "k" if which == "aldo" else "aldo") | (image.max(axis=2) < 60)
    bg = ~(m | other)
    R = int(0.36 * capw)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    disk = (yy ** 2 + xx ** 2) <= R * R
    area = disk.sum()
    H = m.shape[0]
    own = np.zeros(H)
    bad = np.zeros(H)
    for k in range(2 * R + 1):
        w = disk[:, k].astype(float)
        own += correlate1d(m[:, c - R + k].astype(float), w, mode="constant")
        bad += correlate1d(bg[:, c - R + k].astype(float), w, mode="constant")
    ok = (bad <= 0.05 * area) & (own >= 0.3 * area)
    ok[:R] = False
    ok[H - R:] = False
    if not ok.any():
        return {"x": x, "y": None, "note": f"fewer than two caps found ({ncaps}) and no marker found on the column"}
    ib = int(np.argmax(np.where(ok, own, -1)))
    good = set(np.flatnonzero(ok & (own >= own[ib] - 0.02 * area)).tolist())
    lo_r = hi_r = ib
    while lo_r - 1 in good:
        lo_r -= 1
    while hi_r + 1 in good:
        hi_r += 1
    r = (lo_r + hi_r + 1) / 2
    y = yax.to_value(r)
    a, b = yax.to_value(lo_r - 1), yax.to_value(hi_r + 2)
    return {"x": x, "y": y, "lo": min(a, b) - mis, "hi": max(a, b) + mis, "px": [c + 0.5, r],
            "px_lo": lo_r - 1, "px_hi": hi_r + 2,
            "note": f"marker centre (a cap of the error bar is hidden: {ncaps} cap(s) found); error bar not read"}


def read_line(image, at, which):
    xax, yax, xa = calibrate(image)
    m = family(image, which)
    capw = _cap_width(m, xax, [0, 30, 90, 120, 300], 0, xa[0] - 2)
    mis = W.misfit_value(yax)
    out = []
    for x in at:
        c = int(xax.to_pixel(x))
        col = m[: xa[0] - 2, c]
        found = None
        for s, e in W._runs(col):
            if not 10 <= e - s <= 150:
                continue
            r = (s + e) // 2
            # a line continues on both sides; a stem or marker does not (the x positions are
            # chosen more than half a cap width from every data point)
            if m[max(r - 80, 0): r + 80, c - 25].any() and m[max(r - 80, 0): r + 80, c + 25].any():
                found = (s, e)
        if found is None:
            out.append({"x": x, "y": None, "note": "no line-like run on this column"})
            continue
        r = (found[0] + found[1]) / 2
        y = yax.to_value(r)
        half = (found[1] - found[0]) / 2 * abs(yax.b)
        out.append({"x": x, "y": y, "lo": y - half - mis, "hi": y + half + mis, "px": [c + 0.5, r],
                    "px_lo": found[0], "px_hi": found[1],
                    "note": "centre of the model line; interval its thickness"})
    return out
