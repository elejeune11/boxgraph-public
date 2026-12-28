"""Fig. 12, upper family, curve labelled 15: a second, independent reading.

V is the height above the drawn zero line, on the scale of the ordinate's 12 ticks; t is taken along the zero line
from its 7 ticks (0 to 6 msec), sheared by the lean of the upright stroke at t = 0. The curve is followed as the ink
run that continues from column to column, from its start to the upstroke and from its peak to its end.
"""
import numpy as np


def runs(line):
    """Start and end (inclusive) of each stretch of ink in a row or column."""
    d = np.diff(np.concatenate([[0], line.astype(int), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def calibrate(ink):
    h, w = ink.shape
    # the two tall upright strokes: the ordinate, then the stroke at t = 0
    tall = np.flatnonzero(ink[:, : w // 4].sum(0) > 0.35 * h)
    groups = np.split(tall, np.flatnonzero(np.diff(tall) > 10) + 1)
    if len(groups) < 2:
        raise ValueError("the two upright strokes were not found")
    axis_col, zero_col = (int(g.mean()) for g in groups[-2:])  # left of them only the column of numerals

    # ordinate ticks: ink runs in the columns just right of the ordinate
    ticks = []
    for a, b in runs(ink[:, axis_col + 27: axis_col + 42].mean(1) > 0.5):
        if 10 <= b - a <= 40:
            ticks.append((a + b) / 2)
    if len(ticks) != 12:
        raise ValueError(f"expected 12 ordinate ticks, found {ticks}")
    mv = np.arange(110, -1, -10.0)
    slope, row0 = np.polyfit(mv, ticks, 1)
    y_misfit = np.abs(np.polyval([slope, row0], mv) - ticks).max()

    # lean of the upright at t = 0, above the start of curve 15
    pts = []
    for r in range(int(row0 + 85 * slope), int(row0 + 20 * slope)):
        for a, b in runs(ink[r, zero_col - 60: zero_col + 60]):
            if 15 <= b - a <= 40:
                pts.append((r, zero_col - 60 + (a + b) / 2))
    lean, c0 = np.polyfit(*np.array(pts).T, 1)

    # zero line: the lowest thin run near the ordinate's zero, where it stands clear (0 to 3 msec)
    pts = []
    for c in range(zero_col + 60, zero_col + 2050):
        for a, b in runs(ink[int(row0) - 60: int(row0) + 30, c]):
            if 12 <= b - a <= 32 and a > 0:
                pts.append((c, int(row0) - 60 + (a + b) / 2))
    pts = np.array(pts)
    for _ in range(5):
        base = np.polyfit(*pts.T, 1)
        res = pts[:, 1] - np.polyval(base, pts[:, 0])
        pts = pts[np.abs(res) < max(4, 2.5 * res.std())]
    base_misfit = np.abs(pts[:, 1] - np.polyval(base, pts[:, 0])).max()

    # time ticks: narrow runs in the rows just above the zero line
    zero_x = (lean * base[1] + c0) / (1 - lean * base[0])
    cols = [zero_x]
    step = 680.0
    for k in range(1, 7):
        guess = cols[-1] + step
        found = []
        for up in range(18, 90):
            r = int(round(np.polyval(base, guess))) - up
            lo = int(guess) - 60
            found += [lo + (a + b) / 2 for a, b in runs(ink[r, lo: lo + 120]) if 12 <= b - a <= 35]
        if len(found) < 10:
            raise ValueError(f"time tick {k} not found")
        cols.append(float(np.median(found)))
        step = (cols[-1] - cols[0]) / k
    tx = np.polyfit(np.arange(7.0), cols, 1)
    x_misfit = np.abs(np.polyval(tx, np.arange(7.0)) - cols).max()
    return {"scale": -slope, "row0": row0, "axis_col": axis_col, "y_misfit": y_misfit, "lean": lean, "base": base,
            "base_misfit": base_misfit, "tx": tx, "x_misfit": x_misfit, "cols": cols, "ticks": ticks}


def follow(ink, col, run, stop):
    """The run that continues `run` from column `col` to `stop`, column by column.

    Where another line merges with it (the run is suddenly thicker) nothing is recorded, and the curve is carried on
    along its own direction until a run of ordinary thickness is found there again.
    """
    out = {col: run}
    step = 1 if stop > col else -1
    seen = [(col, sum(run) / 2, run[1] - run[0])]
    for c in range(col + step, stop, step):
        last = np.array(seen[-40:])
        slope = np.polyfit(last[:, 0], last[:, 1], 1)[0] if len(last) >= 10 else 0.0
        expect = last[-5:, 1].mean() + slope * (c - last[-5:, 0].mean())
        usual = np.median(last[-15:, 2])
        found = [r for r in runs(ink[:, c]) if r[0] - 12 <= expect <= r[1] + 12]
        if not found:
            if abs(c - last[-1, 0]) > 30:
                break
            continue
        best = min(found, key=lambda r: abs(sum(r) / 2 - expect))
        if best[1] - best[0] > 1.3 * usual + 3 or best[1] - best[0] < 0.6 * usual:
            continue
        seen.append((c, sum(best) / 2, best[1] - best[0]))
        out[c] = best
    return out


def read(image, at):
    ink = np.asarray(image)[..., :3].mean(2) < 128
    cal = calibrate(ink)
    base, tx, scale = cal["base"], cal["tx"], cal["scale"]
    x_of = lambda t: np.polyval(tx, t)  # noqa: E731

    # start: right of the upright, the run between 10 and 20 mV
    c = int(x_of(0.04))
    first = [r for r in runs(ink[:, c]) if 10 < (np.polyval(base, c) - sum(r) / 2) / scale < 20]
    trace = follow(ink, c, first[0], int(x_of(0.9)))
    # peak: the topmost run half way between the 1 and 1.4 msec ticks, then both ways
    c = int(x_of(1.2))
    top = runs(ink[:, c])[0]
    trace.update(follow(ink, c, top, int(x_of(1.05))))
    trace.update(follow(ink, c, top, int(x_of(6.3))))
    # the numeral 6 interrupts the line: its last stretch is the run right of the numeral at the same height
    end = max(trace)
    for c in range(end + 60, int(x_of(6.2))):
        near = [r for r in runs(ink[:, c]) if abs(sum(r) / 2 - sum(trace[end - 20]) / 2) < 25 and r[1] - r[0] < 35]
        if near:
            trace[c] = near[0]

    cc = np.array(sorted(trace))
    mid = np.array([sum(trace[c]) / 2 for c in cc])
    thick = np.array([trace[c][1] - trace[c][0] + 1 for c in cc])

    # the lines' disagreement about zero, at the ordinate
    zero_gap = abs(cal["row0"] - np.polyval(base, cal["axis_col"]))
    out = []
    for t in at:
        row = np.polyval(base, x_of(t))
        note = ""
        for _ in range(30):
            col = x_of(t) + cal["lean"] * (row - np.polyval(base, x_of(t)))
            near = np.abs(cc - col) <= 12
            degree, note = 2, ""
            if t > 3.5:  # below the zero line, where the numerals of the time axis touch or cover the curve
                usual = np.median(thick[np.abs(cc - col) <= 150])
                plain = np.abs(thick - usual) <= 5
                if (near & plain).sum() < 22:
                    near = (np.abs(cc - col) <= 90) & plain
                    degree, note = 1, "a numeral covers or touches the line here: read from the line on both sides of it"
            if near.sum() < 8:
                row = None
                break
            fit = np.polyfit(cc[near] - col, mid[near], degree)
            row, slope = float(fit[-1]), float(fit[-2])
        if row is None:
            out.append({"x": t, "y": None, "note": "the curve was not found here"})
            continue
        height = np.polyval(base, col) - row
        y = height / scale
        # 95 % interval: stroke centre (a sixth of the stroke's own width), zero line, scale, and time through the slope
        pen = np.median(thick[(cc > x_of(1.5)) & (cc < x_of(5.8))]) * 0.8
        centre = pen / 6 * np.hypot(1, slope) + (3 if note else 0)
        zero = np.hypot(zero_gap, cal["base_misfit"])
        time = np.hypot(cal["x_misfit"], 0.003 * abs(height)) * abs(slope)
        err = np.sqrt(centre**2 + zero**2 + cal["y_misfit"] ** 2 + time**2)
        out.append({"x": t, "y": y, "lo": y - err / scale, "hi": y + err / scale, "px": [float(col), row],
                    "px_lo": row - err, "px_hi": row + err, "note": note})
    return out
