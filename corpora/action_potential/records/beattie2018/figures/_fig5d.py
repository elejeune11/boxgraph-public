"""Fig. 5D (page 9, 1000 dpi): shared reading code for the summary-plot panels.

Each panel is a closed black frame with inward tick marks. Calibration, all from the image:
- The frame: rows and columns of black (unsaturated, dark) ink that run over half the crop; the
  bottom, top, left and right lines are the outermost such groups, and an edge value sits at the
  centre of its frame line.
- The inner ticks: short black runs that start at the inner side of the bottom (x) or left (y)
  frame line, grouped by neighbouring columns (rows). On a log axis the labelled (decade) ticks are
  the long ones; the short ones (minor ticks) are left out.
- The ticks, sorted, are matched to the printed labels given by the caller (the frame edges carry
  the first and last label when the caller says so), and each axis is a least-squares line through
  them (linear, or linear in log10); its worst misfit enters every interval.
The curve is found by its colour: the model line is the only blue, (0, 114, 189), and the
experiment is the only pure red, the dashed line. In a column at the requested x a value is the
centre of the colour's run of rows, averaged over 5 columns; its interval is half the run (line
or marker), plus the calibration misfit, plus one pixel. A red point that is not visible but has the
blue line drawn over the place is reported inside the blue band (its value is hidden beneath the
model line). Where a black tick mark covers the curve at the column, the curve is read 8-14 px on
either side and the two reads are averaged (their difference widens the interval). Points on a
frame edge (whose markers are centred on the frame line) are read just inside the frame, with the
change over the next 8 columns (at most 6 px) added to the interval.
"""
import numpy as np

from boxgraph.digitize import Axis


def _masks(image):
    a = image.astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(axis=2), a.min(axis=2)
    black = (mx < 110) & (mx - mn < 50)
    blue = (r < 70) & (g > 80) & (g < 150) & (b > 150) & (b - g > 45)
    red = (r > 190) & (g < 90) & (b < 90)
    return black, {"blue": blue, "red": red}


def _groups(idx, gap=1):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i - cur[-1] > gap):
            out.append(cur)
            cur = []
        if i is not None:
            cur.append(i)
    return out


def frame(black):
    h, w = black.shape
    rows = np.nonzero(black.sum(axis=1) > 0.5 * w)[0]
    cols = np.nonzero(black.sum(axis=0) > 0.5 * h)[0]
    rg, cg = _groups(rows), _groups(cols)
    top, bot = rg[0], rg[-1]
    left, right = cg[0], cg[-1]
    return {"top": (top[0], top[-1]), "bot": (bot[0], bot[-1]), "left": (left[0], left[-1]),
            "right": (right[0], right[-1])}


def _ticks(black, fr, axis):
    """Positions and lengths of the inner ticks on the bottom (axis 'x') or left (axis 'y') frame line."""
    if axis == "x":
        start = fr["bot"][0] - 1
        span = range(fr["left"][1] + 3, fr["right"][0] - 2)
        lim = int(0.15 * (fr["bot"][0] - fr["top"][1]))
        lengths = {}
        for c in span:
            n = 0
            while n < lim and black[start - n, c]:
                n += 1
            lengths[c] = n
    else:
        start = fr["left"][1] + 1
        span = range(fr["top"][1] + 3, fr["bot"][0] - 2)
        lim = int(0.15 * (fr["right"][0] - fr["left"][1]))
        lengths = {}
        for r in span:
            n = 0
            while n < lim and black[r, start + n]:
                n += 1
            lengths[r] = n
    pos = [p for p, n in lengths.items() if 6 <= n < lim]
    out = []
    for g in _groups(sorted(pos)):
        if len(g) <= 14:
            out.append(((g[0] + g[-1]) / 2.0, max(lengths[p] for p in g)))
    return out


def calibrate(image, x_labels, y_labels, x_edges=True, y_edges=True, y_scale="linear", x_scale="linear"):
    """x_labels / y_labels: printed values of every mark used, in order of increasing value. With
    *_edges, the first and last label are the frame edges and the rest the inner ticks."""
    black, masks = _masks(image)
    fr = frame(black)
    xt = _ticks(black, fr, "x")
    yt = _ticks(black, fr, "y")
    if y_scale == "log10" and yt:
        longest = max(n for _, n in yt)
        yt = [(p, n) for p, n in yt if n >= 0.75 * longest]
    xpos = sorted(p for p, _ in xt)
    ypos = sorted((p for p, _ in yt), reverse=True)   # rows: larger value is higher on the page
    if x_edges:
        xpos = [sum(fr["left"]) / 2.0] + xpos + [sum(fr["right"]) / 2.0]
    if y_edges == "bottom":
        ypos = [sum(fr["bot"]) / 2.0] + ypos
    elif y_edges:
        ypos = [sum(fr["bot"]) / 2.0] + ypos + [sum(fr["top"]) / 2.0]
    if len(xpos) != len(x_labels) or len(ypos) != len(y_labels):
        raise ValueError(f"marks found x {len(xpos)} {xpos} vs {len(x_labels)} labels; "
                         f"y {len(ypos)} {ypos} vs {len(y_labels)} labels")
    xa = Axis(x_scale, list(zip(xpos, x_labels)))
    ya = Axis(y_scale, list(zip(ypos, y_labels)))
    return xa, ya, fr, masks


def _run_at(mask, col, half=2):
    c0, c1 = int(round(col)) - half, int(round(col)) + half + 1
    centres, widths = [], []
    for c in range(c0, c1):
        rows = np.nonzero(mask[:, c])[0]
        if len(rows) == 0:
            return None
        g = max(_groups(rows, gap=2), key=len)
        centres.append((g[0] + g[-1]) / 2.0)
        widths.append(g[-1] - g[0] + 1)
    return float(np.mean(centres)), float(np.mean(widths))


def _value_at(masks, cls, col, fr):
    m = masks[cls].copy()
    m[: fr["top"][1] + 1] = False
    m[fr["bot"][0]:] = False
    got = _run_at(m, col)
    note = ""
    if got is None:
        # a black tick mark drawn over the curve: read on both sides of it and take the mean
        for off in (8, 11, 14):
            a, b = _run_at(m, col - off), _run_at(m, col + off)
            if a is not None and b is not None:
                got = ((a[0] + b[0]) / 2.0, max(a[1], b[1]) + abs(a[0] - b[0]))
                note = f"covered by a tick mark at the column; mean of the reads {off} px either side"
                break
    if got is None and cls == "red":
        under = _run_at(masks["blue"], col)
        if under is not None:
            return under[0], under[1], "hidden beneath the model (blue) line; read as inside the blue band"
    if got is None:
        return None, None, "no pixels of this colour in the column"
    return got[0], got[1], note


def read(image, at, x_labels, y_labels, cls, x_edges=True, y_edges=True, y_scale="linear"):
    xa, ya, fr, masks = calibrate(image, x_labels, y_labels, x_edges, y_edges, y_scale)
    mis_x = max(xa.residual_px, 0.5)
    mis_y = max(ya.residual_px, 0.5)
    left_in = fr["left"][1] + 4
    right_in = fr["right"][0] - 4
    out = []
    for x in at:
        col = xa.to_pixel(x)
        extra = 0.0
        note = f"x calibration misfit {mis_x:.1f} px, y {mis_y:.1f} px"
        if col < left_in or col > right_in:
            # on a frame edge: the point's marker is centred on the frame line and its inner half
            # shows; read just inside the frame, and add the change over the next 8 columns
            d = 1 if col < left_in else -1
            c1 = left_in if d == 1 else right_in
            r1 = _value_at(masks, cls, c1, fr)
            r2 = _value_at(masks, cls, c1 + d * 8, fr)
            if r1[0] is None:
                out.append({"x": x, "y": None, "note": "edge point: curve not found just inside the frame"})
                continue
            row, width = r1[0], r1[1]
            # capped at 6 px: a dashed line's next piece can be a different dash or a gap
            extra = min(abs(r1[0] - r2[0]), 6.0) if r2[0] is not None else 6.0
            note += f"; on the frame edge, read {abs(c1 - col):.0f} px inside it (slope allowance {extra:.1f} px)"
            if r1[2]:
                note += "; " + r1[2]
        else:
            row, width, n2 = _value_at(masks, cls, col, fr)
            if row is None:
                out.append({"x": x, "y": None, "note": n2})
                continue
            if n2:
                note += "; " + n2
        half = width / 2.0 + mis_y + 1.0 + extra
        y = ya.to_value(row)
        y1, y2 = ya.to_value(row - half), ya.to_value(row + half)
        out.append({"x": x, "y": float(y), "lo": float(min(y1, y2)), "hi": float(max(y1, y2)),
                    "px": [float(col), float(row)], "px_lo": float(row + half), "px_hi": float(row - half),
                    "note": note})
    return out
