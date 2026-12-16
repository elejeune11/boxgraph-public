"""Shared reading code for the line plots of li2000 (Figs. 2-6, scanned at 1200 dpi).

Axes. Dark pixels are those darker than halfway between paper and ink. The x axis is the
lowest long horizontal dark line of the crop and the y axis the leftmost long vertical one
(boxgraph.digitize.find_axes gives their rough place); the right and top frame lines are the
rightmost and topmost long lines. The row of the x axis line is measured in every column (centre
of the dark run that contains the rough axis row) and fitted by a straight line; so is the column
of the y axis line in every row. The scan is tilted (up to about 27 px over a panel), so every
point is read in skew-corrected coordinates u = c - sy*(r - r_axis), v = r - sx*(c - c_axis),
with sx, sy the fitted slopes of the two axis lines; the tilt is reported in each note.

Ticks. The ticks of these panels point inward. Along the x axis, a tick is a group of at most 30
adjacent columns where ink leaves the top edge of the axis line upward for 8 to 80 px; along the
y axis, rows where ink leaves the right edge of the axis line rightward. The caller gives the
printed labels of the axis ends (e.g. 0 and 400) and the tick step that the labelled ticks and
the unlabelled ticks between them follow (e.g. 50: unlabelled ticks halfway between labels 0, 100,
..., 400). A tick is matched to the nearest tick value by a rough scale from the axis line to the
frame line (the frame carries the end labels), if it is within a quarter step of it; the
calibration value = a + b * pixel is then fitted by least squares to the matched inner ticks only
(a candidate more than 4 px off the fit, such as a curve leaving the axis, is dropped while four
remain). The misfit is the largest residual of the ticks in pixels; the axis and frame lines,
predicted from the fit, are reported in each note, and the calibration uncertainty of an axis is
the larger of the misfit and the distance of those lines from where the fit puts their labels.

Curves. A curve is picked by a seed point (seed_x, seed_y) in data units, chosen on the image
where that curve is clear of the others and of the labels: the dark run nearest it within 30 px,
in the column nearest seed_x that has one. It is then traced column by column in both directions: the next point is the dark run
whose centre lies nearest the row predicted by a straight line through the last observed points,
if it lies within `tol` px and is no longer than the line thickness allows for the local slope;
columns with no such run (gaps of a dashed line, a crossing) are bridged by the prediction for up
to `max_gap` columns. A value at x is the row of a straight line fitted to the observed (not
bridged) points within +-`half` columns of x (widened to 3*half for a dashed line in a gap).

Intervals. The 95% half-width in pixels is the half stroke thickness (median vertical run of the
traced points near x times the cosine of the slope: the centre of the stroke is placed within
it), the y calibration uncertainty and the x calibration uncertainty times the local slope,
added in quadrature, then converted to data units.
"""
import math

import numpy as np

from boxgraph import digitize as D


def mask(image):
    gray = image.astype(float).mean(axis=2)
    return gray < D.dark_threshold(gray)


def _line_fit(d, along, approx, horizontal, width=18):
    """Fit the centre of a long straight line near `approx` (row if horizontal, column if
    vertical) for each position in `along`. Returns (a, b) with centre = a + b*pos, and the
    median thickness."""
    pos, cen, th = [], [], []
    for p in along:
        v = d[:, p] if horizontal else d[p, :]
        lo, hi = int(approx - width), int(approx + width)
        seg = v[lo:hi]
        idx = np.nonzero(seg)[0]
        if len(idx) == 0:
            continue
        # the run containing the point nearest approx
        k = idx[np.argmin(np.abs(idx + lo - approx))]
        s = e = k
        while s - 1 >= 0 and seg[s - 1]:
            s -= 1
        while e + 1 < len(seg) and seg[e + 1]:
            e += 1
        if e - s + 1 > 2 * width - 4:
            continue
        pos.append(p)
        cen.append(lo + (s + e + 1) / 2.0)
        th.append(e - s + 1)
    pos, cen = np.array(pos, float), np.array(cen, float)
    b, a = np.polyfit(pos, cen, 1)
    res = cen - (a + b * pos)
    keep = np.abs(res) < 3
    b, a = np.polyfit(pos[keep], cen[keep], 1)
    return a, b, float(np.median(th))


def _groups(flags, max_w=30):
    out, cur = [], []
    for i, f in enumerate(list(flags) + [False]):
        if f:
            cur.append(i)
        elif cur:
            if len(cur) <= max_w:
                out.append((cur[0] + cur[-1]) / 2.0 + 0.5)
            cur = []
    return out


def _outrun(v, start, step, cap):
    n, k = 0, start
    while 0 <= k < len(v) and v[k] and n <= cap:
        n += 1
        k += step
    return n


def calibrate(image, x_ends, x_step, y_ends, y_step):
    """x_ends, y_ends: printed labels at the axis line and at the frame line. Returns a dict."""
    d = mask(image)
    H, W = d.shape
    fa = D.find_axes(image)
    c0, r0, c1, r1 = fa.box
    xa = _line_fit(d, range(int(c0 + 0.1 * (c1 - c0)), int(c1 - 0.1 * (c1 - c0)), 3), fa.x_axis_row, True)
    ya = _line_fit(d, range(int(r0 + 0.1 * (r1 - r0)), int(r1 - 0.1 * (r1 - r0)), 3), fa.y_axis_col, False)
    xf = _line_fit(d, range(int(r0 + 0.1 * (r1 - r0)), int(r1 - 0.1 * (r1 - r0)), 3), c1 - 2, False)  # right frame
    yf = _line_fit(d, range(int(c0 + 0.1 * (c1 - c0)), int(c1 - 0.1 * (c1 - c0)), 3), r0 + 2, True)  # top frame
    ax_row = lambda c: xa[0] + xa[1] * c  # noqa: E731
    ax_col = lambda r: ya[0] + ya[1] * r  # noqa: E731
    mid_r = (r0 + r1) / 2
    mid_c = (c0 + c1) / 2
    y_axis_c, frame_c = ax_col(ax_row(mid_c)), xf[0] + xf[1] * mid_r
    x_axis_r, frame_r = ax_row(mid_c), yf[0] + yf[1] * mid_c
    # x ticks: upward from the top edge of the x axis line
    flags = np.zeros(W, bool)
    for c in range(int(y_axis_c + 25), int(frame_c - 25)):
        top = int(round(ax_row(c) - xa[2] / 2.0)) - 2
        n = _outrun(d[:, c], top, -1, 120)
        flags[c] = 8 <= n <= 80
    xt = _groups(flags)
    flags = np.zeros(H, bool)
    for r in range(int(frame_r + 25), int(x_axis_r - 25)):
        right = int(round(ax_col(r) + ya[2] / 2.0)) + 2
        n = _outrun(d[r, :], right, 1, 120)
        flags[r] = 8 <= n <= 80
    yt = _groups(flags)

    def match(cands, p0, p1, ends, step):
        v0, v1 = ends
        vals = [v0 + k * step for k in range(1, int(round((v1 - v0) / step)))]
        got = {}
        for p in cands:
            v = v0 + (p - p0) / (p1 - p0) * (v1 - v0)
            k = min(range(len(vals)), key=lambda i: abs(vals[i] - v))
            if abs(vals[k] - v) < 0.25 * abs(step):
                if k not in got or abs(vals[k] - v) < got[k][1]:
                    got[k] = (p, abs(vals[k] - v))
        marks = [(got[k][0], vals[k]) for k in sorted(got)]
        ax = D.Axis("linear", marks)
        # a candidate that is not a tick (a curve leaving the axis) breaks the even spacing: drop
        # the worst mark while it is more than 4 px off the fit and at least four remain
        while ax.residual_px > 4 and len(marks) > 4:
            worst = max(marks, key=lambda m: abs(m[0] - ax.to_pixel(m[1])))
            marks = [m for m in marks if m is not worst]
            ax = D.Axis("linear", marks)
        return ax, marks

    xax, xm = match(xt, y_axis_c, frame_c, x_ends, x_step)
    yax, ym = match(yt, x_axis_r, frame_r, y_ends, y_step)
    # skew-corrected coordinates: u = c - ya_b*(r - x_axis_r) is constant along a line parallel to
    # the y axis, v = r - xa_b*(c - y_axis_c) along one parallel to the x axis; the ticks lie on
    # the axes, where u = c and v = r
    y_axis_c = ax_col(x_axis_r)
    x_axis_r = ax_row(y_axis_c)

    def uv(c, r):
        return c - ya[1] * (r - x_axis_r), r - xa[1] * (c - y_axis_c)

    fr_u = uv(xf[0] + xf[1] * x_axis_r, x_axis_r)[0]
    fr_v = uv(y_axis_c, yf[0] + yf[1] * y_axis_c)[1]
    check = (f"x: {len(xm)} ticks, misfit {xax.residual_px:.1f} px, axis/frame lines at "
             f"{xax.to_value(y_axis_c):.4g}/{xax.to_value(fr_u):.4g}; y: {len(ym)} ticks, misfit "
             f"{yax.residual_px:.1f} px, axis/frame at {yax.to_value(x_axis_r):.4g}/{yax.to_value(fr_v):.4g}; "
             f"tilt {xa[1] * (frame_c - y_axis_c):.1f}/{ya[1] * (x_axis_r - frame_r):.1f} px")
    inner = (y_axis_c + 12, frame_r + 12, frame_c - 12, x_axis_r - 12)
    # calibration uncertainty: the tick misfit, or how far the axis and frame lines (which carry
    # the end labels) lie from where the tick fit puts those labels, whichever is larger
    ex = max(abs(xax.to_pixel(x_ends[0]) - y_axis_c), abs(xax.to_pixel(x_ends[1]) - fr_u))
    ey = max(abs(yax.to_pixel(y_ends[0]) - x_axis_r), abs(yax.to_pixel(y_ends[1]) - fr_v))
    mx = max(xax.residual_px, ex, 0.5)
    my = max(yax.residual_px, ey, 0.5)
    check += f"; calibration uncertainty x {mx:.1f} px, y {my:.1f} px"
    return {"d": d, "x": xax, "y": yax, "check": check, "box": inner, "uv": uv, "mx": mx, "my": my}


def runs_in(d, c, box):
    r0, r1 = int(box[1]), int(box[3])
    v = d[r0:r1, c]
    out, s = [], None
    for i, f in enumerate(list(v) + [False]):
        if f and s is None:
            s = i
        elif not f and s is not None:
            out.append((r0 + s, r0 + i))
            s = None
    return out


def trace(cal, seed_x, seed_y, thick=16, tol=14, max_gap=70, fit_n=60, exclude=()):
    """Trace the curve that passes nearest the point (seed_x, seed_y) in data units: a point
    picked on the image, clear of the other curves and labels, that only says which curve is
    meant (the first dark run within 30 px of it, searching columns outward from seed_x).
    exclude: boxes (c0, r0, c1, r1) of labels and legends whose ink is ignored."""
    d = cal["d"].copy()
    for (a, b, c, e) in exclude:
        d[int(b):int(e), int(a):int(c)] = False
    box = cal["box"]
    c_seed = int(round(cal["x"].to_pixel(seed_x)))
    r_seed = cal["y"].to_pixel(seed_y)
    seed = None
    for dc in range(0, 60):
        for c in (c_seed + dc, c_seed - dc):
            rs = [((s + e) / 2.0) for s, e in runs_in(d, c, box) if e - s <= 3 * thick]
            rs = [r for r in rs if abs(r - r_seed) <= 30]
            if rs and seed is None:
                seed = (c, min(rs, key=lambda r: abs(r - r_seed)))
        if seed is not None:
            break
    if seed is None:
        return {}
    pts = {seed[0]: (seed[1], True, thick)}
    for step in (1, -1):
        obs = [(seed[0], seed[1])]
        gap = 0
        c = seed[0] + step
        while box[0] <= c <= box[2]:
            recent = obs[-fit_n:]
            if len(recent) >= 5:
                cc = np.array([p[0] for p in recent], float)
                rr = np.array([p[1] for p in recent], float)
                b, a = np.polyfit(cc, rr, 1)
            else:
                a, b = recent[-1][1], 0.0
                cc = None
            pred = a + b * c
            maxlen = thick * math.sqrt(1 + b * b) + 8 if len(recent) >= 5 else 3 * thick
            cands = [((s + e) / 2.0, e - s) for s, e in runs_in(d, c, box)]
            cands = [x for x in cands if abs(x[0] - pred) <= tol + 0.5 * abs(b) and x[1] <= maxlen]
            if cands:
                r, ln = min(cands, key=lambda x: abs(x[0] - pred))
                pts[c] = (r, True, ln)
                obs.append((c, r))
                gap = 0
            else:
                gap += 1
                if gap > max_gap:
                    break
                pts[c] = (pred, False, 0)
            c += step
    return pts


def value_at(cal, pts, xs, half=15):
    out = []
    xa, ya = cal["x"], cal["y"]
    mx, my = cal["mx"], cal["my"]
    obs = [cal["uv"](k, r) for k, (r, ok, _) in sorted(pts.items()) if ok]
    lens = {cal["uv"](k, r)[0]: ln for k, (r, ok, ln) in pts.items() if ok}
    for x in xs:
        c = xa.to_pixel(x)  # u coordinate of x
        got = None
        for h in (half, 3 * half):
            near = [(u, v) for u, v in obs if abs(u - c) <= h]
            left = [k for k, _ in near if k < c]
            right = [k for k, _ in near if k > c]
            if len(near) >= 5 and left and right:
                got = near
                break
        if got is None:
            out.append({"x": x, "y": None, "note": "no traced ink on both sides of this x"})
            continue
        cc = np.array([k for k, _ in got], float)
        rr = np.array([r for _, r in got], float)
        b, a = np.polyfit(cc, rr, 1)
        r = a + b * c
        # stroke thickness across the line: the median vertical run times cos(slope)
        thick = float(np.median([lens[u] for u, _ in got])) / math.sqrt(1 + b * b)
        hw = math.sqrt((thick / 2.0) ** 2 + my ** 2 + (b * mx) ** 2)
        y = ya.to_value(r)
        y1, y2 = ya.to_value(r - hw), ya.to_value(r + hw)
        # back to image pixels for the overlay (inverse of uv, to first order)
        pc = c + (c - cal["uv"](c, r)[0])
        pr = r + (r - cal["uv"](pc, r)[1])
        out.append({"x": x, "y": float(y), "lo": float(min(y1, y2)), "hi": float(max(y1, y2)),
                    "px": [float(pc), float(pr)], "px_lo": float(pr - hw), "px_hi": float(pr + hw),
                    "note": f"stroke {thick:.0f} px; " + cal["check"]})
    return out


# per panel: printed end labels and tick step of the x and y axes (Figs. 2-6)
FIGS = {"fig2a": ((0.0, 1.0), 0.1, (0.0, 0.10), 0.01), "fig2b": ((0.0, 1.0), 0.1, (0.0, 0.12), 0.02),
        "fig3": ((0.0, 400.0), 50.0, (0.0, 0.10), 0.01), "fig4": ((0.0, 400.0), 50.0, (0.0, 0.02), 0.005),
        "fig5": ((0.0, 400.0), 50.0, (0.0, 20.0), 2.0), "fig6": ((0.0, 400.0), 50.0, (0.0, 2.0), 0.25)}


def read_curve(image, at, fig, seed_x, seed_y):
    cal = calibrate(image, *FIGS[fig])
    pts = trace(cal, seed_x, seed_y)
    if not pts:
        return [{"x": float(x), "y": None, "note": "seed curve not found"} for x in at]
    return value_at(cal, pts, [float(x) for x in at])
