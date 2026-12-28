"""Second, independent reading of Fig. 4 (p. 12): the smooth curve beta_n drawn from eqn. (13).

Everything is found in the image: the two axis lines, the tick marks of the abscissa (the tall mark is V = 0,
the marks are 10 mV apart) and of the left ordinate (0.1 apart, the abscissa itself is 0). The curve is the thin
line that starts on the right frame and is followed to the left; where a filled marker sits on it the line is
taken from the nearest clean columns on both sides.
"""
import numpy as np


def _runs(v):
    p = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.where(p == 1)[0], np.where(p == -1)[0] - 1))


def _edges(gray, dark):
    """Axis lines: the abscissa (rows), the left ordinate and the right frame (columns)."""
    rs = dark.sum(1)
    rows = np.where(rs > 0.9 * rs.max())[0]
    rows = rows[rows > 0.6 * dark.shape[0]]          # the abscissa is in the lower part of the crop
    top, bot = _runs(np.isin(np.arange(dark.shape[0]), rows))[-1]
    cs = dark[:top].sum(0)
    cols = _runs(cs > 0.8 * cs.max())
    left, right = cols[0], cols[-1]
    return (top, bot), left, right


def calibrate(image):
    gray = np.asarray(image, dtype=float)[..., :3].mean(2)
    dark = gray < 128
    (top, bot), left, right = _edges(gray, dark)

    # abscissa: tick marks stand on the axis line, inside the plot
    lw = bot - top + 1
    height = np.zeros(dark.shape[1], dtype=int)      # how far dark ink rises above the axis line, per column
    for c in range(left[1] + 5, right[0] - 5):
        col = dark[:top, c][::-1]
        z = np.where(~col)[0]
        height[c] = z[0] if len(z) else top
    cand = []
    for a, b in _runs(height >= 1.5 * lw):
        w = b - a + 1
        if 0.4 * lw <= w <= 2.0 * lw:
            cand.append(((a + b) / 2.0, int(np.median(height[a:b + 1]))))
    # the regular set: spacing from the median gap of neighbours, then a robust line through the marks
    cs = np.array([c for c, _ in cand])
    gaps = np.diff(cs)
    sp = np.median(gaps[(gaps > 0.5 * np.median(gaps)) & (gaps < 1.5 * np.median(gaps))])
    # V = 0 is the mark with the long thin vertical stroke drawn above it
    def stroke(c):
        n = 0
        ci = int(round(c))
        for r in range(top - 30 * lw, top):
            if dark[r, ci]:
                a = ci
                while dark[r, a - 1]:
                    a -= 1
                b = ci
                while dark[r, b + 1]:
                    b += 1
                n += (b - a + 1) <= 1.5 * lw
        return n
    c_zero = max(cs, key=stroke)
    k = np.round((cs - c_zero) / sp)
    ok = np.abs(cs - c_zero - k * sp) < 0.12 * sp
    for _ in range(3):
        ax, bx = np.polyfit(k[ok] * 10.0, cs[ok], 1)
        res = cs - (ax * k * 10.0 + bx)
        ok = np.abs(res) < 0.08 * sp
    ax, bx = np.polyfit(k[ok] * 10.0, cs[ok], 1)
    x_misfit = float(np.sqrt(np.mean((cs[ok] - (ax * k[ok] * 10.0 + bx)) ** 2)))

    # ordinate: tick marks stick out of the left axis line to the right
    cw = left[1] - left[0] + 1
    length = np.zeros(dark.shape[0], dtype=int)
    for r in range(0, top - 5):
        row = dark[r, left[1] + 1:]
        z = np.where(~row)[0]
        length[r] = z[0] if len(z) else 0
    yt = []
    for a, b in _runs(length >= 1.0 * cw):
        w = b - a + 1
        if 0.4 * lw <= w <= 2.0 * lw and length[a:b + 1].max() < 12 * cw:
            yt.append((a + b) / 2.0)
    yt = np.array(sorted(yt, reverse=True))           # from the abscissa upwards
    r0 = (top + bot) / 2.0
    spy = np.median(np.diff(-yt))
    j = np.round((r0 - yt) / spy)
    oky = (np.abs(r0 - yt - j * spy) < 0.12 * spy) & (j >= 1) & (j <= 10)
    rows = np.concatenate([[r0], yt[oky]])
    vals = np.concatenate([[0.0], j[oky] * 0.1])
    ay, by = np.polyfit(vals, rows, 1)
    y_misfit = float(np.sqrt(np.mean((rows - (ay * vals + by)) ** 2)))
    return dict(dark=dark, top=top, bot=bot, left=left, right=right, lw=lw, ax=ax, bx=bx, ay=ay, by=by,
                x_misfit=x_misfit, y_misfit=y_misfit, n_x=int(ok.sum()), n_y=len(rows),
                x_ticks=cs[ok], y_ticks=rows)


def _line(dark, cal):
    """The beta_n line: per column, the centre of the run that continues the line. It is picked up at V = 25 mV,
    where nothing else is drawn between the abscissa and 0.5 but the two curves and beta_n is the upper one, and
    followed both ways. Columns where the run is thicker than the line (a marker on it) give no centre."""
    top, right, left = cal["top"], cal["right"], cal["left"]
    c0 = int(round(cal["ax"] * 25.0 + cal["bx"]))
    r_half = int(round(cal["ay"] * 0.5 + cal["by"]))
    a, b = [t for t in _runs(dark[:top - 2, c0]) if t[0] > r_half][0]
    start = (a + b) / 2.0
    w0 = float(np.median([t[1] - t[0] + 1 for cc in range(c0 - 60, c0 + 61)
                          for t in _runs(dark[:top - 2, cc]) if t[0] - 8 <= start <= t[1] + 8]))
    centre = {}

    def thin(col):
        return [t for t in _runs(dark[:top - 2, col]) if t[1] - t[0] + 1 <= 1.4 * w0]

    for step, stop in ((1, right[0] - 2), (-1, left[1] + 2)):
        prev = start
        for col in range(c0, stop, step):
            best = None
            for a, b in _runs(dark[:top - 2, col]):
                if a - 4 <= prev <= b + 4:
                    best = (a, b)
            if best is not None and best[1] - best[0] + 1 <= 1.4 * w0:
                centre[col] = (best[0] + best[1]) / 2.0
                prev = centre[col]
                continue
            # on or behind a marker: the line is picked up again where a thin run near the last level goes on,
            # nearly level, for the next columns (a marker edge or the steep alpha_n line does not)
            for a, b in thin(col):
                m = (a + b) / 2.0
                if abs(m - prev) > 3 * w0:
                    continue
                ok = True
                for k in range(1, 13):
                    cc = col + step * k
                    if not (left[1] < cc < right[0]) or not any(abs((u + v) / 2.0 - m) <= 3 for u, v in thin(cc)):
                        ok = False
                        break
                if ok:
                    centre[col] = m
                    prev = m
                    break
    return centre, w0


def read(image, at):
    cal = calibrate(image)
    dark = cal["dark"]
    centre, w0 = _line(dark, cal)
    clean = np.array(sorted(centre))
    out = []
    for x in at:
        col = cal["ax"] * x + cal["bx"]
        ci = int(round(col))
        # clean columns within a few line widths on each side of the position
        near = clean[np.abs(clean - col) <= 1.5 * w0]
        if len(near) >= 3 and near.min() <= col <= near.max():
            rows = np.array([centre[c] for c in near])
            p = np.polyfit(near, rows, 1)
            row = float(np.polyval(p, col))
            extra, note = 0.0, "line read directly"
        else:
            lo = clean[clean < col][-25:]
            hi = clean[clean > col][:25]
            if len(lo) < 5 or len(hi) < 5:
                out.append({"x": x, "y": None, "note": "the line is not clear of markers near this position"})
                continue
            gap = hi.min() - lo.max()
            if gap > 12 * w0:
                out.append({"x": x, "y": None, "note": "the line is covered by markers over too long a stretch"})
                continue
            cc = np.concatenate([lo, hi])
            rows = np.array([centre[c] for c in cc])
            p = np.polyfit(cc, rows, 1)
            row = float(np.polyval(p, col))
            extra = 0.25 * w0
            note = "a marker covers the line here: interpolated between clean columns %d and %d" % (lo.max(), hi.min())
        y = (row - cal["by"]) / cal["ay"]
        # 95% interval: half the line thickness, the calibration misfit of both axes (x through the slope), 1 px
        slope = abs(p[0])
        half_px = np.sqrt((0.5 * w0) ** 2 + (2 * cal["y_misfit"]) ** 2 + (2 * cal["x_misfit"] * slope) ** 2
                          + 1.0 + extra ** 2)
        half = half_px / abs(cal["ay"])
        out.append({"x": x, "y": float(y), "lo": float(y - half), "hi": float(y + half),
                    "px": [float(col), row], "px_lo": row - half_px, "px_hi": row + half_px, "note": note})
    return out
