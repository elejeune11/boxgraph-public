"""Fig. 7 (p. 8): calibration shared by the point and the curve readings.

The scan is slightly sheared: the abscissa falls about 20 px over the plot at 900 dpi and the ordinate
leans by a few px, by different angles. So each axis is located as a line: the ordinate as the middle of
its dark run in each row (col = c0 + t*row), the abscissa as the middle of its dark run in each column
(row = r0 + s*col), rows/columns crossed by a tick or the curve left out. y ticks are the marks running
right from the ordinate, labelled 0.1 ... 1.0 upward (ten); x ticks are the marks standing up from the
abscissa, labelled 10, 20, 30 msec, with 0 where the axes cross. Then
    y = a * (row - s*col) + b    (y constant along the abscissa direction), fitted to the ten y ticks,
    x = g * (col - t*row) + d    (x constant along the ordinate direction), fitted to 0, 10, 20, 30.
The misfit of each is the largest tick residual in px.
"""
import numpy as np


def group(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def calibrate(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    # ordinate: rough column, then a line through the run middles
    c_guess = int(np.argmax(dark[:, : W // 3].sum(axis=0)))
    pr, pc = [], []
    for r in range(int(0.1 * H), int(0.8 * H)):
        seg = np.nonzero(dark[r, c_guess - 25:c_guess + 26])[0]
        if seg.size == 0:
            continue
        g = group(list(seg))
        g = [q for q in g if q[0] <= 25 + 3 and q[-1] >= 25 - 3]
        if len(g) == 1 and len(g[0]) < 20 and not dark[r, c_guess + 26:c_guess + 40].any():
            pr.append(r)
            pc.append(c_guess - 25 + 0.5 * (g[0][0] + g[0][-1]))
    t, c0 = np.polyfit(pr, pc, 1)
    # abscissa
    r_guess = int(np.argmax(dark[H // 2:].sum(axis=1))) + H // 2
    qc, qr = [], []
    for c in range(int(c0) + 60, W - 20):
        seg = np.nonzero(dark[r_guess - 30:r_guess + 31, c])[0]
        if seg.size == 0:
            continue
        g = group(list(seg))
        if len(g) == 1 and len(g[0]) < 20 and not dark[r_guess - 45:r_guess - 32, c].any():
            qc.append(c)
            qr.append(r_guess - 30 + 0.5 * (g[0][0] + g[0][-1]))
    s, r0 = np.polyfit(qc, qr, 1)

    def colax(r):
        return c0 + t * r

    def rowax(c):
        return r0 + s * c

    # y ticks: dark from 14 to 40 px right of the ordinate's middle
    yt = [r for r in range(int(0.02 * H), int(rowax(c0)) - 30)
          if dark[r, int(colax(r)) + 14:int(colax(r)) + 40].all()]
    yg = [float(np.mean(q)) for q in group(yt) if len(q) >= 4]
    # keep a regular ladder of ten, counted up from the lowest
    yg = sorted(yg, reverse=True)
    d = np.diff(yg)
    step = float(np.median(d))
    lad = [yg[0]]
    for v in yg[1:]:
        if abs((lad[-1] - v) - abs(step)) < 0.12 * abs(step):
            lad.append(v)
    lad = lad[:10]
    ylab = 0.1 * np.arange(1, len(lad) + 1)
    yrow = np.array(lad) - s * colax(np.array(lad))
    a, b = np.polyfit(yrow, ylab, 1)
    misy = float(np.max(np.abs(np.polyval([a, b], yrow) - ylab)) / abs(a))
    # x ticks: dark from 14 to 40 px above the abscissa's middle
    xt = [c for c in range(int(c0) + 40, W - 5) if dark[int(rowax(c)) - 40:int(rowax(c)) - 14, c].all()]
    xg = [float(np.mean(q)) for q in group(xt) if len(q) >= 4]
    # origin: where the axes cross
    rx = r0
    for _ in range(5):
        cx = colax(rx)
        rx = rowax(cx)
    xs = np.array([cx] + xg)
    xr = np.array([rx] + [rowax(c) for c in xg])
    xlab = 10.0 * np.arange(len(xs))
    xcol = xs - t * xr
    g_, d_ = np.polyfit(xcol, xlab, 1)
    misx = float(np.max(np.abs(np.polyval([g_, d_], xcol) - xlab)) / abs(g_))
    return {"dark": dark, "t": t, "c0": c0, "s": s, "r0": r0, "a": a, "b": b, "g": g_, "d": d_,
            "misy": misy, "misx": misx, "yticks": lad, "xticks": xg, "origin": (cx, rx),
            "y_at_abscissa": float(a * (rx - s * cx) + b),
            "colax": colax, "rowax": rowax}


def to_xy(cal, c, r):
    return (cal["g"] * (c - cal["t"] * r) + cal["d"], cal["a"] * (r - cal["s"] * c) + cal["b"])
