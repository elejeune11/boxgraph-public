"""Second, independent reading of Fig. 8 (p. 17): the open markers (m_inf of axons 17, 20, 21).

Method, all from the image:
- the two axis lines are the columns and rows that are dark over most of the plot; the tick marks
  are the dark runs that leave them (to the right of the ordinate, above the abscissa);
- ordinate: 22 ticks, every 0.05; the lowest is 0 and the printed labels 0.1 ... 1.0 sit at every
  second one. Abscissa: 26 ticks, every 5 mV; the printed labels -110 ... +10 sit at every second
  one, so the first tick is -115 and the last +10. Ticks are numbered by their spacing, so a tick
  hidden by the curve leaves a gap, not a shift;
- a straight line is fitted to each axis; its largest misfit goes into every interval;
- an open marker is found by its enclosed white interior (a hole in the ink), and its position is
  the centroid of that interior. Where two markers overlap, each cuts the other's interior, and the
  centroid of what is left is off. For every hole with another hole close by, the whole interior is
  therefore restored first: the interior of an undisturbed marker of each shape (square, circle,
  triangle up, triangle down; the one of median size) is slid over the hole, and the positions kept
  are those where it covers the hole and its remainder is hidden under ink. The position is the
  middle of those, and their extent goes into the interval.
- the legend (the four markers under "Axon", right of -30 mV and above 0.93) is left out.
"""
import numpy as np
from scipy import ndimage, signal


def _runs(v):
    """Start, end (inclusive) of each run of True in a 1-D array."""
    d = np.diff(np.concatenate([[0], np.asarray(v).astype(int), [0]]))
    return list(zip(np.nonzero(d == 1)[0].tolist(), (np.nonzero(d == -1)[0] - 1).tolist()))


def _ticks(strip, lo, hi, max_w):
    return [(a + b) / 2 + 0.5 for a, b in _runs(strip) if a >= lo and b <= hi and 3 <= b - a + 1 <= max_w]


def _number(pix):
    """Tick index by spacing: a missing tick leaves a gap in the numbering."""
    pix = np.sort(np.asarray(pix, float))
    step = float(np.median(np.diff(pix)))
    idx = np.rint(np.cumsum(np.concatenate([[0.0], np.diff(pix) / step]))).astype(int)
    return pix, idx


def calibrate(image):
    ink = np.asarray(image, float)[..., :3].mean(axis=2) < 128
    h, w = ink.shape
    colsum = ink[:, : w // 3].sum(axis=0)
    cols = np.nonzero(colsum > 0.6 * colsum.max())[0]
    ya0, ya1 = int(cols.min()), int(cols.max())            # ordinate line
    rowsum = ink[h // 2:, :].sum(axis=1)
    rows = np.nonzero(rowsum > 0.6 * rowsum.max())[0] + h // 2
    xa0, xa1 = int(rows.min()), int(rows.max())            # abscissa line
    lw = ya1 - ya0 + 1
    c = ya1 + lw + lw // 2
    ypix = _ticks(ink[:, c - 2:c + 3].mean(axis=1) > 0.5, 0, xa1, 2 * lw)
    r = xa0 - lw - lw // 2
    xpix = _ticks(ink[r - 2:r + 3, :].mean(axis=0) > 0.5, ya1 + lw, w, 2 * lw)
    ypix, yi = _number(ypix)
    xpix, xi = _number(xpix)
    yval = 0.05 * (yi.max() - yi)                          # lowest tick is 0
    xval = -115.0 + 5.0 * xi                               # first tick is -115 (the one before "-110")
    fx, fy = np.polyfit(xpix, xval, 1), np.polyfit(ypix, yval, 1)
    xres = np.abs(np.polyval(fx, xpix) - xval) / abs(fx[0])
    yres = np.abs(np.polyval(fy, ypix) - yval) / abs(fy[0])
    return {"ink": ink, "fx": fx, "fy": fy, "x_misfit_px": float(xres.max()), "y_misfit_px": float(yres.max()),
            "n_xticks": len(xpix), "n_yticks": len(ypix), "x_last": float(xval.max()), "y_top": float(yval.max()),
            "lw": lw, "axis_col": ya1, "axis_row": xa0}


def _holes(cal):
    ink, lw = cal["ink"], cal["lw"]
    h, w = ink.shape
    lab, _ = ndimage.label(~ink)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        r0, r1, c0, c1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if r0 == 0 or c0 == 0 or r1 == h or c1 == w:
            continue                                        # the background
        if c0 <= cal["axis_col"] or r1 >= cal["axis_row"] - 2:
            continue                                        # outside the axes, or closed by the abscissa
        m = lab[sl] == i
        if m.sum() < lw * lw // 2:
            continue                                        # specks
        rr, cc = np.nonzero(m)
        r, c = rr.mean() + r0 + 0.5, cc.mean() + c0 + 0.5
        x, y = float(np.polyval(cal["fx"], c)), float(np.polyval(cal["fy"], r))
        if x > -30.0 and y > 0.93:
            continue                                        # the legend
        out.append({"mask": m, "r0": r0, "c0": c0, "area": int(m.sum()), "r": r, "c": c,
                    "fill": m.sum() / m.size, "skew": rr.mean() - (m.shape[0] - 1) / 2})
    return out


def _shape(hole):
    """A triangle's interior widens downwards (up) or upwards (down); a square fills its box, a circle does not."""
    width = hole["mask"].sum(axis=1).astype(float)
    k = max(1, len(width) // 3)
    widening = (width[-k:].mean() - width[:k].mean()) / width.max()
    if widening > 0.3:
        return "triangle up"
    if widening < -0.3:
        return "triangle down"
    return "square" if hole["fill"] > 0.81 else "circle"


def _corners(m):
    """How many corners of the hole's bounding box the hole fills: a square's interior fills them, a circle's does not."""
    k0, k1 = max(2, m.shape[0] // 4), max(2, m.shape[1] // 4)
    return sum(float(q.mean()) > 0.6 for q in (m[:k0, :k1], m[:k0, -k1:], m[-k0:, :k1], m[-k0:, -k1:]))


def _restore(hole, templates, ink, pad):
    """Slide each undisturbed interior over the hole; return shape(s), centre (row, col), extents, hidden share."""
    m = hole["mask"]
    hh, ww = m.shape
    r0, c0 = hole["r0"] - pad, hole["c0"] - pad
    win_ink = ink[r0:r0 + hh + 2 * pad, c0:c0 + ww + 2 * pad]
    obs = np.zeros(win_ink.shape, float)
    obs[pad:pad + hh, pad:pad + ww] = m
    white = (~win_ink).astype(float)
    fits = {}
    for name, t in templates.items():
        tm = t["mask"].astype(float)
        inside = signal.correlate(obs, tm, mode="valid")       # hole covered by the interior
        stray = signal.correlate(white, tm, mode="valid")      # white under the interior
        cost = (m.sum() - inside) + (stray - inside)           # hole left out + white that is not this hole
        k = np.unravel_index(np.argmin(cost), cost.shape)
        lab, _ = ndimage.label(cost <= cost[k] + 0.03 * tm.sum())
        rr, cc = np.nonzero(lab == lab[k])
        fits[name] = {"cost": float(cost[k]), "hidden": float(np.mean((tm.sum() - stray)[rr, cc]) / tm.sum()),
                      "r": (r0 + rr.min() + t["cr"], r0 + rr.max() + t["cr"]),
                      "c": (c0 + cc.min() + t["cc"], c0 + cc.max() + t["cc"])}
    # which shape: the hole's own if that fits; otherwise every shape that can hold the hole,
    # a square only if the hole has a square's corners and a circle only if it has not
    ok = [n for n in fits if fits[n]["cost"] <= 0.1 * m.sum()] or [min(fits, key=lambda n: fits[n]["cost"])]
    own = _shape(hole)
    if own in ok and not (own == "circle" and _corners(m) >= 2):
        ok = [own]
    else:
        drop = "circle" if _corners(m) >= 2 else "square"
        ok = [n for n in ok if n != drop] or ok
        if "square" in ok or "circle" in ok:
            ok = [n for n in ok if n in ("square", "circle")]
    rlo, rhi = min(fits[n]["r"][0] for n in ok), max(fits[n]["r"][1] for n in ok)
    clo, chi = min(fits[n]["c"][0] for n in ok), max(fits[n]["c"][1] for n in ok)
    return (" or ".join(ok), (rlo + rhi) / 2, (clo + chi) / 2, (rhi - rlo) / 2, (chi - clo) / 2,
            max(fits[n]["hidden"] for n in ok))


def read(image, at):
    cal = calibrate(image)
    ink = cal["ink"]
    holes = _holes(cal)
    size = float(np.sqrt(np.median([o["area"] for o in holes])))
    for o in holes:
        o["near"] = any(p is not o and np.hypot(p["r"] - o["r"], p["c"] - o["c"]) < 2.5 * size for p in holes)
    templates = {}
    for name in ("square", "circle", "triangle up", "triangle down"):
        clean = sorted((o for o in holes if not o["near"] and _shape(o) == name), key=lambda o: o["area"])
        if clean:
            t = clean[len(clean) // 2]
            rr, cc = np.nonzero(t["mask"])
            templates[name] = {"mask": t["mask"], "cr": rr.mean() + 0.5, "cc": cc.mean() + 0.5}
    slope = abs(cal["fy"][0])
    out = []
    for o in holes:
        r, c, half, note = o["r"], o["c"], 2.0, f"open marker ({_shape(o)}), centroid of its interior of {o['area']} px"
        if o["near"] and templates:
            name, r, c, er, ec, hidden = _restore(o, templates, ink, int(2 * size))
            half = 3.0 + er
            note = (f"open marker ({name}) overlapping another; interior of {o['area']} px restored from an undisturbed "
                    f"{name}, up to {hidden:.0%} of it hidden; centre free by +-{er:.0f} px in y, +-{ec:.0f} px in x")
        half += cal["y_misfit_px"]
        y = float(np.polyval(cal["fy"], r))
        out.append({"x": float(np.polyval(cal["fx"], c)), "y": y, "lo": y - half * slope, "hi": y + half * slope,
                    "px": [float(c), float(r)], "px_lo": float(r - half), "px_hi": float(r + half), "note": note})
    return sorted(out, key=lambda p: p["x"])
