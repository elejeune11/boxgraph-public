"""Shared reading code for Fig. 3 of morris2021 (PDF p. 5): Bland-Altman plots, method minus
experimental flow against their average, one dot per point, a solid bias line and two dashed lines
at the limits of agreement.

The panel is a raster embedded in the PDF; rendered at 1200 dpi one source pixel is a block of `px`
page pixels (the thickness of the x axis line). Only the printed tick labels are typed in (by each
wrapper).

Calibration
  axes      ink is gray < 128; the x axis is the lowest group of rows with ink over 30% of the
            width, the y axis the column group with the longest unbroken run of ink above it.
  x ticks   ticks point into the plot: runs of ink standing on the x axis, 1.5-5 source pixels
            long; centres matched left to right to the labels beyond 0 (50, 100, 150, 200; the 0
            tick is the y axis). Straight-line fit; largest misfit reported.
  y ticks   runs right of the y axis, 1.5-5 source pixels long, with no more ink in the 15
            source pixels beyond them (the first dash of a dashed line is as long as a tick but is
            followed by the next dash); centres matched bottom to top to the labels above the
            lowest (whose tick merges with the x axis). A tick that merges with a dashed line
            starting at the axis is missing; the found ticks are then placed on the regular
            spacing (their smallest gap) and matched to their labels by that count.
Lines
  inside the plot box (clear of the axes and ticks), rows whose ink covers over 35% of the box
  width, grouped: the three groups, bottom to top, are the lower limit, the bias and the upper
  limit (the solid line covers the width, the dashed ones over half of it; no row of dots does).
  Value: the group's centre row; interval +- (half the group's thickness + misfit + half a
  source pixel).
Dots
  the ink in the box opened with a vertical segment three pixels longer than the thickest line:
  the lines and dashes vanish, the dots (taller than the lines) stay, also where they sit on a
  line; the rest is labelled in blobs. The dot diameter d is the median height of blobs no wider
  than they are tall and of at least 2 x 2 source pixels. A blob taller (wider) than 1.75 d holds
  round(h/d) (round(w/d)) dots, laid evenly over it. Each dot: centre of its share of the blob; interval +- (d/2 + misfit)
  for a lone dot, +- (d + misfit) for a dot in a fused blob. Dots lying on a line where the line
  was not erased are found as one blob with the line stub; dots hidden behind other dots cannot
  be found.
"""

import numpy as np
from scipy import ndimage


def groups(idx, gap=1):
    out, cur = [], []
    for i in idx:
        if cur and i > cur[-1] + gap:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _run(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def _fit(pos, labels, what):
    if 3 <= len(pos) < len(labels):
        # a tick hidden in a line that starts at the axis: place each found tick on the regular
        # spacing (the smallest gap between found ticks), the first found tick on the first label
        p = np.array(pos, float)
        gap = float(np.min(np.abs(np.diff(p))))
        k = np.rint((p - p[0]) / (gap if p[-1] > p[0] else -gap)).astype(int)
        if k.max() < len(labels) and len(set(k)) == len(k):
            labels = [labels[i] for i in k]
    if len(pos) != len(labels):
        raise ValueError(f"{what}: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    p = np.array(pos, float)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis


def calibrate(image, x_labels, y_labels):
    g = image[..., :3].astype(float).mean(axis=2)
    d = g < 128
    H, W = d.shape
    rs = d.sum(1)
    xr = groups(np.flatnonzero(rs > 0.3 * W))[-1]
    colrun = np.array([max((len(q) for q in groups(np.flatnonzero(d[: xr[0], c]))), default=0) for c in range(W)])
    yc = groups(np.flatnonzero(colrun > 0.6 * colrun.max()))[0]
    px = len(xr)
    above = np.array([_run(d[: xr[0]][::-1, c]) for c in range(W)])
    above[: yc[-1] + 1] = 0
    tick = (above >= 1.5 * px) & (above <= 5 * px)
    xt = [float(np.mean(q)) + 0.5 for q in groups(np.flatnonzero(tick))]
    xa, xb, xm = _fit(xt, x_labels, "x axis")
    right = np.zeros(H, int)
    for r in range(xr[0] - px):
        n = _run(d[r, yc[-1] + 1:])
        if 1.5 * px <= n <= 5 * px:
            beyond = d[r, yc[-1] + 1 + n + 1: yc[-1] + 1 + n + 15 * px]
            if not beyond.any():
                right[r] = n
    yt = sorted([float(np.mean(q)) + 0.5 for q in groups(np.flatnonzero(right > 0))], reverse=True)
    ya, yb, ym = _fit(yt, y_labels, "y axis")
    box = np.zeros((H, W), bool)
    top = groups(np.flatnonzero(colrun[yc[0]: yc[-1] + 1].max() > 0))  # placeholder, not used
    del top
    rows_ax = np.flatnonzero(d[:, yc[0]])
    box[rows_ax.min() + 2 * px: xr[0] - 5 * px, yc[-1] + 5 * px + 1:] = True
    # the right edge of the box: the end of the x axis line
    xend = int(np.flatnonzero(d[xr[0]])[-1])
    box[:, xend - 2 * px:] = False
    return {"d": d, "px": px, "xr": xr, "yc": yc, "x": (xa, xb, xm), "y": (ya, yb, ym), "box": box}


def lines(cal):
    d, box, px = cal["d"], cal["box"], cal["px"]
    cols = np.flatnonzero(box.any(axis=0))
    width = len(cols)
    cover = (d & box).sum(axis=1)
    gr = groups(np.flatnonzero(cover > 0.35 * width))
    return gr


def read_lines(image, at, x_labels, y_labels):
    """The three horizontal lines, at = ["-1", "0", "1"]: lower limit, bias, upper limit."""
    cal = calibrate(image, x_labels, y_labels)
    gr = lines(cal)
    ya, yb, ym = cal["y"]
    px = cal["px"]
    cols = np.flatnonzero(cal["box"].any(axis=0))
    gr = sorted(gr, key=lambda q: -q[0])  # bottom first
    out = []
    for i, a in enumerate(at):
        if len(gr) != 3:
            out.append({"x": a, "y": None, "note": f"{len(gr)} line rows found, not 3"})
            continue
        q = gr[i]
        row = (q[0] + q[-1] + 1) / 2.0
        h = len(q) / 2.0 + ym + px / 2.0
        y = ya + yb * row
        lo, hi = sorted([ya + yb * (row + h), ya + yb * (row - h)])
        col = float(cols[0] + (0.15 + 0.35 * i) * (cols[-1] - cols[0]))
        out.append({"x": a, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [col, row],
                    "px_lo": float(row - h), "px_hi": float(row + h),
                    "note": f"{['lower limit', 'bias', 'upper limit'][i]} line, {len(q)} px thick; misfit y {ym:.1f} px"})
    return out


def read_dots(image, x_labels, y_labels):
    cal = calibrate(image, x_labels, y_labels)
    d, box, px = cal["d"], cal["box"], cal["px"]
    m = d & box
    th = max(len(q) for q in lines(cal))
    m = ndimage.binary_opening(m, structure=np.ones((th + 3, 1), bool))
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    objs = ndimage.find_objects(lab)
    hs = []
    for k, s in enumerate(objs, start=1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if h >= 2 * px and w >= 2 * px and w <= h * 1.2 and h <= w * 1.2:
            hs.append((h + w) / 2.0)
    dm = float(np.median(hs))
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    band = np.zeros(m.shape[0], bool)
    for q in lines(cal):
        band[max(q[0] - px, 0): q[-1] + px + 1] = True
    out = []
    for k, s in enumerate(objs, start=1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        area = (lab[s] == k).sum()
        if area < 0.4 * dm * dm * 0.785:
            continue
        r0, r1 = s[0].start, s[0].stop
        inb = band[r0:r1]
        extra = 0.0
        if inb.any() and not inb.all():
            # a dot touching a line: the line's rows add to the blob's height
            heff = h - int(inb.sum())
            if inb[0] or inb[-1]:
                # the dot is on one side of the line: its outer edge is its own, the inner edge is lost in the line
                if heff < 1.75 * dm:
                    h_used = None
                    edge = r1 if inb[0] else r0
                    rr_one = edge - dm / 2.0 if inb[0] else edge + dm / 2.0
                    extra = int(inb.sum()) / 2.0
                else:
                    h_used = heff
            else:
                h_used = h
        else:
            h_used = h
        if h_used is None:
            nr, rows_at = 1, [rr_one]
        else:
            nr = max(1, int(round(h_used / dm))) if h_used > 1.75 * dm else 1
            rows_at = [r0 + (i + 0.5) * h / nr for i in range(nr)]
        nc = max(1, int(round(w / dm))) if w > 1.75 * dm else 1
        fused = nr * nc > 1
        for rr in rows_at:
            for j in range(nc):
                cc = s[1].start + (j + 0.5) * w / nc
                hy = (dm if fused else dm / 2.0) + ym + extra
                y = ya + yb * rr
                lo, hi = sorted([ya + yb * (rr + hy), ya + yb * (rr - hy)])
                out.append({"x": float(xa + xb * cc), "y": float(y), "lo": float(lo), "hi": float(hi),
                            "px": [float(cc), float(rr)], "px_lo": float(rr - hy), "px_hi": float(rr + hy),
                            "note": (f"one of {nr * nc} dots in a fused blob" if fused else "lone dot")
                            + ("; touches a line: centre half a dot in from its outer edge" if extra else "")
                            + f"; x +-{abs(xb) * ((dm if fused else dm / 2) + xm):.2g}; dot {dm:.0f} px; misfit x {xm:.1f} px, y {ym:.1f} px"})
    out.sort(key=lambda p: (p["x"], p["y"]))
    return out
