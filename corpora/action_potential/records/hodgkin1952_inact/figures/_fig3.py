"""Fig. 3 (p. 4): calibration, circles and curve traces shared by the eight Fig. 3 readings.

Crop at 900 dpi around the plot, ordinate labels 0 ... 2.0 and abscissa labels 0 ... 25 msec included.
The scan is slightly sheared: the ordinate leans by about 25 px over the plot and the abscissa by a few
px, so each axis is located as a line through the middles of its dark runs (the ordinate's run in each
row, col = c0 + t*row; the abscissa's run in each column, row = r0 + s*col), outliers (ticks, curves,
circles crossing the axis) rejected by refitting.

y ticks: the marks running right from the ordinate (rows dark from 12 to 36 px right of its middle),
labelled 0.5, 1.0, 1.5, 2.0 upward; the abscissa is the 0 of the y scale (its "0" label sits on it). The
1.0 tick is blurred by the circle and the four curves that meet at t = 0 and is kept only if its run is
as thin as the others. x ticks: the marks standing up from the abscissa (columns dark from 14 to 34 px
above its middle), labelled 5, 10, 15, 20, 25 msec, with 0 where the axes cross. Ticks are labelled by
counting steps of the smallest tick spacing from the zero; then
    y = a * (row - s*col) + b,   x = g * (col - t*row) + d,
each fitted by least squares; the misfit is the largest tick residual in px.

Circles: open circles are the white holes their rings enclose, 22-34 px across and 480-760 px in area
(the digit and letter holes of the labels are smaller, narrower or larger). The column of four circles
at the far right, beyond the ends of the curves, is the set of 't = infinity' points with no abscissa:
any circle that shares its column (within 15 px) with two or more others is left out. The circle where
the four curves meet at t = 0 (x < 0.4 msec) is the normalization point shared by all four curves and
is left out of each.

Curves: the four smooth curves are identified by their order at 18 msec, top to bottom V1 = +31, +16,
-8, -29 mV (the labels written beside them at the right). The circles are blanked first; each curve is
then followed column by column, left and right from 18 msec, taking the dark run nearest the position
extrapolated from the last 30 columns; a run longer than a curve crossing can be at that slope (an
arrow or label touching it) or none within reach leaves a gap, filled by the extrapolation and never
read. Each circle is assigned to the curve passing nearest its centre in its column.
"""
import numpy as np
from scipy import ndimage as ndi

ORDER = ["V31", "V16", "Vm8", "Vm29"]


def group(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def runs_in(line, lo, hi, minlen=1):
    seg = np.nonzero(line[lo:hi])[0]
    return [(lo + q[0], lo + q[-1]) for q in group(list(seg)) if q[-1] - q[0] + 1 >= minlen]


def robust_line(u, v, tol=3.0, it=6):
    u, v = np.asarray(u, float), np.asarray(v, float)
    keep = np.ones(u.size, bool)
    for _ in range(it):
        k, m = np.polyfit(u[keep], v[keep], 1)
        res = np.abs(v - (k * u + m))
        new = res < max(tol, 2.5 * np.median(res[keep]))
        if (new == keep).all():
            break
        keep = new
    return k, m


def calibrate(image):
    dark = image.astype(float).mean(axis=2) < 128
    H, W = dark.shape
    # ordinate: the long dark column in the left quarter
    c_guess = int(np.argmax(dark[:, : W // 4].sum(axis=0)))
    pr, pc = [], []
    for r in range(int(0.05 * H), int(0.92 * H)):
        rr = [q for q in runs_in(dark[r], max(c_guess - 60, 0), c_guess + 60) if 5 <= q[1] - q[0] + 1 <= 22]
        if rr:
            q = min(rr, key=lambda z: abs(0.5 * (z[0] + z[1]) - c_guess))
            pr.append(r)
            pc.append(0.5 * (q[0] + q[1]))
    t, c0 = robust_line(pr, pc)
    # abscissa: the long dark row in the lower half
    r_guess = int(np.argmax(dark[H // 2:].sum(axis=1))) + H // 2
    qc, qr = [], []
    for c in range(int(c0 + t * r_guess) + 60, W - 5):
        rr = [q for q in runs_in(dark[:, c], r_guess - 60, min(r_guess + 60, H)) if 5 <= q[1] - q[0] + 1 <= 22]
        if rr:
            q = min(rr, key=lambda z: abs(0.5 * (z[0] + z[1]) - r_guess))
            if abs(0.5 * (q[0] + q[1]) - r_guess) < 15:
                qc.append(c)
                qr.append(0.5 * (q[0] + q[1]))
    s, r0 = robust_line(qc, qr)
    # the abscissa's extent: columns with its run near the line
    on = [c for c, r in zip(qc, qr) if abs(r - (r0 + s * c)) < 4]
    c_end = max(on)

    def colax(r):
        return c0 + t * r

    def rowax(c):
        return r0 + s * c

    # origin: the crossing
    rx = r0
    for _ in range(6):
        cx = colax(rx)
        rx = rowax(cx)
    # y ticks
    yt = [r for r in range(int(0.02 * H), int(rx) - 40)
          if dark[r, int(round(colax(r))) + 12:int(round(colax(r))) + 36].all()]
    yg = [(float(np.mean(q)), len(q)) for q in group(yt) if 4 <= len(q)]
    thick = float(np.median([n for _, n in yg]))
    yg = [v for v, n in yg if n <= 1.5 * thick]
    step_y = min(rx - v for v in yg)
    ylab = [0.0] + [0.5 * round((rx - v) / step_y) for v in yg]
    yrows = np.array([rx] + yg)
    ycols = colax(yrows)
    yrow = yrows - s * ycols
    a, b = np.polyfit(yrow, ylab, 1)
    misy = float(np.max(np.abs(np.polyval([a, b], yrow) - ylab)) / abs(a))
    # x ticks
    xt = [c for c in range(int(cx) + 40, c_end + 20)
          if dark[int(round(rowax(c))) - 34:int(round(rowax(c))) - 14, c].all()]
    xg = [float(np.mean(q)) for q in group(xt) if 4 <= len(q) <= 30]
    step_x = min(v - cx for v in xg)
    xlab = [0.0] + [5.0 * round((v - cx) / step_x) for v in xg]
    xcols = np.array([cx] + xg)
    xrows = rowax(xcols)
    xcol = xcols - t * xrows
    g, d = np.polyfit(xcol, xlab, 1)
    misx = float(np.max(np.abs(np.polyval([g, d], xcol) - xlab)) / abs(g))
    return {"dark": dark, "t": t, "c0": c0, "s": s, "r0": r0, "a": a, "b": b, "g": g, "d": d,
            "misy": misy, "misx": misx, "origin": (cx, rx), "c_end": c_end, "yticks": yg, "xticks": xg,
            "ylab": ylab, "xlab": xlab, "colax": colax, "rowax": rowax}


def to_xy(cal, c, r):
    return (cal["g"] * (c - cal["t"] * r) + cal["d"], cal["a"] * (r - cal["s"] * c) + cal["b"])


def col_at(cal, x, r):
    return (x - cal["d"]) / cal["g"] + cal["t"] * r


def row_at(cal, y, c):
    return (y - cal["b"]) / cal["a"] + cal["s"] * c


def circles(cal):
    dark = cal["dark"]
    holes = ndi.binary_fill_holes(dark) & ~dark
    lab, n = ndi.label(holes)
    found = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if not (22 <= h <= 34 and 22 <= w <= 34):
            continue
        area = int((lab[sl] == i).sum())
        if not (480 <= area <= 760):
            continue
        c = 0.5 * (sl[1].start + sl[1].stop - 1)
        r = 0.5 * (sl[0].start + sl[0].stop - 1)
        if c < cal["colax"](r) - 30 or r > cal["rowax"](c) - 10:
            continue
        found.append({"c": c, "r": r, "rad": 0.5 * max(h, w)})
    for f in found:
        f["x"], f["y"] = to_xy(cal, f["c"], f["r"])
        f["t_inf"] = sum(abs(o["c"] - f["c"]) < 15 for o in found) - 1 >= 2
    return found


def traces(cal, circ):
    """Rows of the four curves in every column from just right of the ordinate to the curves' end."""
    dark = cal["dark"].copy()
    H, W = dark.shape
    yy, xx = np.mgrid[0:H, 0:W]
    for f in circ:
        m = (slice(max(int(f["r"]) - 40, 0), int(f["r"]) + 41), slice(max(int(f["c"]) - 40, 0), int(f["c"]) + 41))
        dark[m] &= (yy[m] - f["r"]) ** 2 + (xx[m] - f["c"]) ** 2 > (f["rad"] + 13) ** 2
    top = int(row_at(cal, 1.95, cal["origin"][0]))
    c_start = int(round(col_at(cal, 18.0, cal["origin"][1] - 600)))
    start = None
    for dc in range(0, 60, 3):
        for c in (c_start + dc, c_start - dc):
            rr = runs_in(dark[:, c], top, int(cal["rowax"](c)) - 20, minlen=5)
            if len(rr) == 4:
                start = (c, [0.5 * (q[0] + q[1]) for q in rr])
                break
        if start:
            break
    c_lo = int(cal["colax"](cal["origin"][1])) + 25
    out = {}
    for k, name in enumerate(ORDER):
        rows, ok = {start[0]: start[1][k]}, {start[0]: True}
        for direction, stop in ((-1, c_lo), (1, W - 5)):
            hist = [(start[0], start[1][k])]
            c = start[0] + direction
            miss = 0
            while (c >= stop if direction < 0 else c <= stop):
                pts = hist[-30:]
                if len(pts) >= 5:
                    sl, ic = np.polyfit([p[0] for p in pts], [p[1] for p in pts], 1)
                    pred = sl * c + ic
                else:
                    sl, pred = 0.0, hist[-1][1]
                reach = 25 + 1.5 * abs(sl)
                lim = 18 + 14 * abs(sl)
                rr = runs_in(dark[:, c], top, int(cal["rowax"](c)) - 20, minlen=3)
                best = min(rr, key=lambda z: abs(0.5 * (z[0] + z[1]) - pred)) if rr else None
                if best and abs(0.5 * (best[0] + best[1]) - pred) < reach and best[1] - best[0] + 1 <= lim:
                    r = 0.5 * (best[0] + best[1])
                    rows[c], ok[c] = r, True
                    hist.append((c, r))
                    miss = 0
                else:
                    rows[c], ok[c] = pred, False
                    miss += 1
                    if miss > 120:  # the curve has ended
                        break
                    hist.append((c, pred))
                c += direction
        out[name] = (rows, ok)
    return out, dark


def calibrate_all(image):
    cal = calibrate(image)
    circ = circles(cal)
    tr, masked = traces(cal, circ)
    for f in circ:
        best, dist = None, None
        for name, (rows, ok) in tr.items():
            c = int(round(f["c"]))
            if c in rows:
                dd = abs(rows[c] - f["r"])
                if dist is None or dd < dist:
                    best, dist = name, dd
        f["curve"], f["dist"] = best, dist
    return cal, circ, tr, masked


def read_points(image, name):
    cal, circ, _, _ = calibrate_all(image)
    out = []
    for f in circ:
        if f["t_inf"] or f["x"] < 0.4 or f["curve"] != name:
            continue
        dpx = 3.0 + cal["misy"]
        dy = dpx * abs(cal["a"])
        out.append({"x": round(float(f["x"]), 2), "y": float(f["y"]), "lo": float(f["y"] - dy), "hi": float(f["y"] + dy),
                    "px": [float(f["c"]), float(f["r"])], "px_lo": float(f["r"] + dpx), "px_hi": float(f["r"] - dpx),
                    "note": "open circle %.0f px from the curve; interval: 3 px of centring plus %.1f px y-scale misfit"
                            % (f["dist"], cal["misy"])})
    out.sort(key=lambda z: z["x"])
    return out


def read_curve(image, at, name):
    cal, _, tr, masked = calibrate_all(image)
    rows, ok = tr[name]
    out = []
    for x in at:
        r = cal["origin"][1] - 600
        for _ in range(4):
            c = int(round(col_at(cal, x, r)))
            if c not in rows:
                break
            r = rows[c]
        if c not in rows or not all(ok.get(c + k, False) for k in (-6, -3, 0, 3, 6)):
            out.append({"x": x, "y": None, "note": "the curve is not traced cleanly in this column"})
            continue
        rr = [q for q in runs_in(masked[:, c], 0, masked.shape[0]) if q[0] - 2 <= r <= q[1] + 2]
        length = (rr[0][1] - rr[0][0] + 1) if rr else 12
        slope = abs(rows.get(c + 10, r) - rows.get(c - 10, r)) / 20.0
        dpx = 2.0 + length / 6.0 + cal["misy"] + slope * cal["misx"]
        _, y = to_xy(cal, c, r)
        dy = dpx * abs(cal["a"])
        out.append({"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "px_lo": float(r + dpx), "px_hi": float(r - dpx), "note": "middle of a %d px run" % length})
    return out
