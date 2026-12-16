"""Fig. 4 (page 3, 1200 dpi): shared reading code for the two drawn curves of the gK-V figure.

which = "hh" (the lower curve, labelled 'HH n_oo^4(V)') or "revised" (the upper curve through the circles).

Calibration, all from the image:
- the x axis is the row with the most ink (its centre is the middle of its band of rows); the y axis is
  the column with the most ink (its centre is the middle of its band of columns) and sits at V = 0 mV
  (the axis crosses the abscissa between the ticks labelled -40 and 40, at the place of the 0 tick);
- the x ticks are the narrow (< 25 px) vertical stubs standing 8-45 px above the axis line; from the left
  they are -40 and -20 mV, then the axis line (0 mV) and the right end stub at 40 mV. A straight line is
  fitted through these four and its largest misfit is added to every interval;
- the y ticks: 0 at the x axis, 0.5 the short stub right of the y axis that ends before 100 px, 1.0 the
  stub at the top of the y axis (the axis turns right into it). A straight line is fitted through
  the three and its largest misfit is added to every interval.
The curve: in the column of each requested V, the runs of ink above the x axis band, keeping only runs
shorter than 60 px that end clear of the axis band (not tick stubs) (circles are about 70 px across, so a column through a circle is avoided by choosing
the V positions). The HH curve is the lowest run, the revised curve the next one above it; the positions
are chosen clear of the circles, the leader lines and the labels (checked on the overlay).
A value is the centre of the run; its interval is half the run plus 2 px plus the calibration misfits.
"""
import numpy as np


def _band_centre(idx, around):
    idx = np.asarray(idx)
    sel = idx[np.abs(idx - around) < 30]
    return float(sel.mean())


def _groups(idx, gap=3):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def calibrate(ink):
    rsum, csum = ink.sum(axis=1), ink.sum(axis=0)
    ar = _band_centre(np.nonzero(rsum > 0.8 * rsum.max())[0], int(rsum.argmax()))
    yc = _band_centre(np.nonzero(csum > 0.8 * csum.max())[0], int(csum.argmax()))
    ari, yci = int(round(ar)), int(round(yc))
    # x ticks: narrow full stubs above the axis line
    stub = ink[ari - 45:ari - 8].mean(axis=0) > 0.95
    groups = [g for g in _groups(np.nonzero(stub)[0]) if len(g) < 25 and abs(np.mean(g) - yc) > 30]
    cols = sorted(float(np.mean(g)) for g in groups)
    left = [c for c in cols if c < yc]
    right = [c for c in cols if c > yc]
    xs_px = [left[-2], left[-1], yc, right[-1]]
    xs_mv = [-40.0, -20.0, 0.0, 40.0]
    px, bx = np.polyfit(xs_px, xs_mv, 1)
    xmis = float(np.max(np.abs(np.polyval([px, bx], xs_px) - xs_mv)))
    # y ticks
    seg = ink[:, yci + 20:yci + 80].all(axis=1)
    beyond = ink[:, yci + 100:yci + 125].any(axis=1)
    half_rows = _groups(np.nonzero(seg & ~beyond)[0])
    half = float(np.mean(half_rows[0]))
    top_rows = _groups(np.nonzero(seg)[0])
    one = float(np.mean(min(top_rows, key=lambda g: g[0])))
    ys_px, ys_v = [ar, half, one], [0.0, 0.5, 1.0]
    py, byy = np.polyfit(ys_px, ys_v, 1)
    ymis = float(np.max(np.abs(np.polyval([py, byy], ys_px) - ys_v)))
    return {"ar": ar, "yc": yc, "px": px, "bx": bx, "py": py, "by": byy, "xmis": xmis, "ymis": ymis,
            "desc": f"x ticks at cols {[round(c) for c in xs_px]} (misfit {xmis:.2f} mV); "
                    f"y 0/0.5/1 at rows {ar:.0f}/{half:.0f}/{one:.0f} (misfit {ymis:.4f})"}


def read_curve(image, at, which):
    ink = image[..., :3].astype(int).max(axis=2) < 128
    cal = calibrate(ink)
    res = []
    for V in at:
        c = int(round((V - cal["bx"]) / cal["px"]))
        col = ink[: int(cal["ar"]) - 15, c - 1:c + 2].any(axis=1)
        # runs reaching the cut just above the axis band are tick stubs, not the curve
        runs = [(g[0], g[-1]) for g in _groups(np.nonzero(col)[0], gap=2)
                if g[-1] - g[0] + 1 < 60 and g[-1] < int(cal["ar"]) - 20]
        runs.sort(key=lambda r: r[0])
        k = -1 if which == "hh" else -2
        if len(runs) < (1 if which == "hh" else 2):
            res.append({"x": V, "y": None, "note": f"no {which} curve found at column {c}"})
            continue
        a, b = runs[k]
        row = (a + b) / 2.0
        half = (b - a + 1) / 2.0 + 2.0
        y = float(np.polyval([cal["py"], cal["by"]], row))
        # the x misfit moves the column: add the curve's change over that shift (local slope from c +- 10)
        slope = 0.0
        rr = []
        for cc in (c - 10, c + 10):
            cl = ink[: int(cal["ar"]) - 15, cc - 1:cc + 2].any(axis=1)
            rn = [(g[0], g[-1]) for g in _groups(np.nonzero(cl)[0], gap=2) if g[-1] - g[0] + 1 < 60]
            rn = [r for r in rn if abs((r[0] + r[1]) / 2.0 - row) < 40]
            if rn:
                rr.append(min(((r[0] + r[1]) / 2.0 for r in rn), key=lambda z: abs(z - row)))
        if len(rr) == 2:
            slope = abs(rr[1] - rr[0]) / 20.0
        shift_rows = slope * cal["xmis"] / abs(cal["px"])
        e = (half + shift_rows) * abs(cal["py"]) + cal["ymis"]
        res.append({"x": V, "y": y, "lo": y - e, "hi": y + e, "px": [float(c), float(row)],
                    "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"run rows {a}-{b}; {cal['desc']}"})
    return res
