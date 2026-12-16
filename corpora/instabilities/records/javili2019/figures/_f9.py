"""Fig. 9 (p. 16): shared reading code for the twelve panels (vector graphics, rendered at 2100 dpi).

Each panel is a plot frame (black, about 8 px thick at 2100 dpi): a top line, a left line, a bottom
axis line that stops short of the right edge (the axis label sits there) and a right line that stops
short of the bottom. Ticks point inward from all four sides.

Calibration, all from the image:
- x: tick marks hanging from the top frame line. On the g_cr panels (log axis) the long ticks are the
  printed 10 and 100 and the left frame is the printed 1; the short ticks (2...9, 20...90, 200...)
  are used only to check the fit. On the l_cr panels the eight ticks are the printed 2...9 (labels
  2...8 printed, 9 unlabelled but evenly spaced) and the left frame is the printed 1.
- y: tick marks pointing left from the right frame line, evenly spaced, and the bottom axis line,
  which carries the printed bottom label (0, or 2 on two of the l_cr panels); each tick is the
  next printed label (step 0.2, 5 or 2).
- misfit: the largest distance between a mark and the fitted line, never less than 0.5 px.

Curves:
- the analytical solution (solid grey line, about 21 px thick): grey pixels (mean 150-225, unsaturated),
  opened with a 9 px disk so antialiased dot and text edges drop out; at each requested x, the centres of
  the clean grey runs (one run in the column, not merged with a dot) in columns within +-15 px are fitted
  with a straight line; where dots cover the line and fewer than five columns are clean, the window
  widens to +-40 or +-80 px with a quadratic fit. Interval: half the line thickness, the fit residual
  and the calibration misfits.
- the finite element results (black dots, about 16 px across): dark pixels inside the frame, the frame
  lines removed and the rest opened with a 9 px disk (ticks and text strokes are thinner and drop out).
  Each connected blob is one dot or a chain of touching dots; a chain is split into
  round(area / median single-dot area) parts of equal pixel count, in column order. Each part gives
  one point at its centroid. Interval: half the part's height (at least the dot radius) and the
  y misfit. A dot cut by a frame line keeps its centre one radius below its top (or above its bottom).
"""
import math

import numpy as np
from scipy import ndimage


def _disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _longest(v):
    best, bs, be, s = 0, 0, 0, None
    for i, x in enumerate(list(v) + [False]):
        if x and s is None:
            s = i
        elif not x and s is not None:
            if i - s > best:
                best, bs, be = i - s, s, i
            s = None
    return best, bs, be


def frame(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    hl = [(r, *_longest(dark[r])) for r in range(H)]
    hrows = [r for r, n, s, e in hl if n > 0.4 * W]
    hgroups = _groups(hrows)
    top_g, bot_g = hgroups[0], hgroups[-1]
    top = (top_g[0] + top_g[-1]) / 2 + 0.5
    bottom = (bot_g[0] + bot_g[-1]) / 2 + 0.5
    _, tc0, tc1 = _longest(dark[top_g[len(top_g) // 2]])
    _, bc0, bc1 = _longest(dark[bot_g[len(bot_g) // 2]])
    vl = [(c, *_longest(dark[:, c])) for c in range(W)]
    vcols = [c for c, n, s, e in vl if n > 0.4 * (bottom - top) and abs(s - top_g[0]) < 12]
    vgroups = _groups(vcols)
    left_g, right_g = vgroups[0], vgroups[-1]
    left = (left_g[0] + left_g[-1]) / 2 + 0.5
    right = (right_g[0] + right_g[-1]) / 2 + 0.5
    right_end = max(_longest(dark[:, c])[2] for c in right_g)
    return dict(dark=dark, gray=gray, top_g=top_g, bot_g=bot_g, left_g=left_g, right_g=right_g, top=top,
                bottom=bottom, left=left, right=right, right_end=right_end, axis_end=bc1, W=W, H=H)


def _ticks(lengths):
    """Group neighbouring positions with a run of 10 px or more into ticks (at most 10 px wide)."""
    pos = sorted(p for p, n in lengths.items() if n >= 10)
    out = []
    for g in _groups(pos):
        if len(g) <= 10:
            out.append(((g[0] + g[-1]) / 2 + 0.5, max(lengths[p] for p in g)))
    return out


def _run_from(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def calibrate(image, xscale, y_bottom, y_step):
    F = frame(image)
    d = F["dark"]
    r0 = F["top_g"][-1] + 1
    c_lo, c_hi = F["left_g"][-1] + 1, F["right_g"][0]
    xt = _ticks({c: _run_from(d[r0:, c]) for c in range(c_lo + 3, c_hi - 3)})
    cR = F["right_g"][0] - 1
    yt = _ticks({r: _run_from(d[r, :cR + 1][::-1]) for r in range(F["top_g"][-1] + 3, min(F["right_end"],
                                                                                         F["bot_g"][0]) - 3)})
    notes = []
    if xscale == "log10":
        longest = max(n for _, n in xt)
        major = [c for c, n in xt if n >= 0.75 * longest]
        minor = [c for c, n in xt if n < 0.75 * longest]
        if len(major) != 2:
            raise ValueError(f"expected two long x ticks (10, 100), found {len(major)}")
        xp = [F["left"]] + major
        xv = [0.0, 1.0, 2.0]  # log10 of 1, 10, 100
    else:
        cols = [c for c, _ in xt]
        if len(cols) != 8:
            raise ValueError(f"expected eight x ticks (2...9), found {len(cols)}")
        xp = [F["left"]] + cols
        xv = [float(v) for v in range(1, 10)]
        minor = []
    bx, ax = np.polyfit(xp, xv, 1)
    xmis = max(0.5, float(np.max(np.abs(np.array(xp) - (np.array(xv) - ax) / bx))))
    if minor:
        # short ticks: log10(k * 10^d), k = 2...9; each matched to the nearest predicted position
        pred = [(math.log10(k * 10 ** e) - ax) / bx for e in range(0, 3) for k in range(2, 10)]
        res = [min(abs(c - p) for p in pred) for c in minor]
        notes.append(f"{len(minor)} short x ticks lie within {max(res):.1f} px of their log positions")
    rows = sorted(r for r, _ in yt)
    sp = float(np.median(np.diff(rows[::-1]) * -1)) if len(rows) > 1 else None
    yp = [F["bottom"]] + rows
    yv = [y_bottom] + [y_bottom + y_step * round((F["bottom"] - r) / sp) for r in rows]
    by, ay = np.polyfit(yp, yv, 1)
    ymis = max(0.5, float(np.max(np.abs(np.array(yp) - (np.array(yv) - ay) / by))))
    notes.append(f"x misfit {xmis:.2f} px from {len(xp)} marks, y misfit {ymis:.2f} px from {len(yp)} marks")
    cal = dict(F=F, ax=ax, bx=bx, ay=ay, by=by, xmis=xmis, ymis=ymis, xscale=xscale, note="; ".join(notes))
    return cal


def xval(cal, c):
    u = cal["ax"] + cal["bx"] * c
    return 10 ** u if cal["xscale"] == "log10" else u


def xpix(cal, v):
    u = math.log10(v) if cal["xscale"] == "log10" else v
    return (u - cal["ax"]) / cal["bx"]


def yval(cal, r):
    return cal["ay"] + cal["by"] * r


def _interior(cal, pad):
    F = cal["F"]
    m = np.zeros((F["H"], F["W"]), bool)
    r0, r1 = F["top_g"][-1] + 1 + pad, F["bot_g"][0] - pad
    c0, c1 = F["left_g"][-1] + 1 + pad, F["right_g"][0] - pad
    m[r0:r1, c0:c1] = True
    # the axis label below the end of the right frame line, beyond the end of the bottom axis line
    m[F["right_end"] - 2:, F["axis_end"] - 2:] = False
    return m


def read_line(image, at, xscale, y_bottom, y_step, half_window=15):
    cal = calibrate(image, xscale, y_bottom, y_step)
    g = cal["F"]["gray"]
    rgb = image.astype(float)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    mask = (g > 150) & (g < 225) & (sat < 25) & _interior(cal, 2)
    mask = ndimage.binary_opening(mask, structure=_disk(4))
    out = []
    for xv in at:
        pc = xpix(cal, xv)
        # where finite element dots sit on the line, clean columns are few: widen the window
        # (+-15, +-40, +-80 px) and fit a quadratic instead of a line in the wider ones
        for hw, deg in ((half_window, 1), (40, 2), (80, 2)):
            pts, halves = [], []
            for c in range(int(pc) - hw, int(pc) + hw + 1):
                if not (0 <= c < mask.shape[1]):
                    continue
                rows = np.nonzero(mask[:, c])[0]
                runs = [(r[0], r[-1]) for r in _groups(rows)]
                runs = [r for r in runs if r[1] - r[0] + 1 >= 12]
                if len(runs) == 1:
                    pts.append((c + 0.5, (runs[0][0] + runs[0][1]) / 2 + 0.5))
                    halves.append((runs[0][1] - runs[0][0] + 1) / 2)
            if len(pts) >= 5 * deg:
                break
        if len(pts) < 5 * deg:
            out.append({"x": xv, "y": None, "note": f"fewer than {5 * deg} clean grey columns near x = {xv:g}"})
            continue
        P = np.array(pts)
        # the line is about 21 px thick; a run much thicker is grey merged with a dot's halo
        th = float(np.median(halves))
        keep = np.array(halves) <= 1.3 * th
        P = P[keep]
        coef = np.polyfit(P[:, 0] - pc, P[:, 1], deg)
        row = float(coef[-1])
        slope = float(coef[-2])
        resid = float(np.max(np.abs(P[:, 1] - np.polyval(coef, P[:, 0] - pc))))
        h = th + resid + cal["ymis"] + abs(slope) * cal["xmis"] + 0.5
        y, a, b = yval(cal, row), yval(cal, row - h), yval(cal, row + h)
        out.append({"x": xv, "y": y, "lo": min(a, b), "hi": max(a, b), "px": [pc, row],
                    "px_lo": row - h, "px_hi": row + h,
                    "note": f"{len(P)} clean columns within +-{hw} px (fit degree {deg}), line half-thickness "
                            f"{th:.1f} px; {cal['note']}"})
    return out


def read_dots(image, xscale, y_bottom, y_step):
    cal = calibrate(image, xscale, y_bottom, y_step)
    F = cal["F"]
    inner = _interior(cal, 0)
    mask = F["dark"] & inner
    mask = ndimage.binary_opening(mask, structure=_disk(4))
    lab, n = ndimage.label(mask)
    objs = ndimage.find_objects(lab)
    blobs = []
    for i, sl in enumerate(objs, start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        rr = rr + sl[0].start
        cc = cc + sl[1].start
        blobs.append((rr, cc))
    # single dots: blobs about as wide as tall
    singles = [len(rr) for rr, cc in blobs
               if 0.75 <= (cc.max() - cc.min() + 1) / (rr.max() - rr.min() + 1) <= 1.33]
    a1 = float(np.median(singles))
    radius = math.sqrt(a1 / math.pi)
    top_in, bot_in = F["top_g"][-1] + 1, F["bot_g"][0] - 1
    left_in = F["left_g"][-1] + 1
    out = []
    for rr, cc in blobs:
        if len(rr) < 0.4 * a1:
            continue
        k = max(1, int(round(len(rr) / a1)))
        order = np.argsort(cc + 1e-3 * rr, kind="stable")
        for part in np.array_split(order, k):
            r, c = rr[part], cc[part]
            rc, cm = r.mean() + 0.5, c.mean() + 0.5
            note = "" if k == 1 else f"one of {k} touching dots, split by area"
            if r.max() >= bot_in - 1 and r.max() - r.min() + 1 < 2 * radius - 1:
                rc = r.min() + radius
                note = (note + "; " if note else "") + "cut by the bottom axis line: centre one radius below its top"
            elif r.min() <= top_in and r.max() - r.min() + 1 < 2 * radius - 1:
                rc = r.max() + 1 - radius
                note = (note + "; " if note else "") + "cut by the top frame line: centre one radius above its bottom"
            if c.min() <= left_in and c.max() - c.min() + 1 < 2 * radius - 1:
                cm = c.max() + 1 - radius
                note = (note + "; " if note else "") + "cut by the left frame line: centre one radius left of its right edge"
            h = max(radius, (r.max() - r.min() + 1) / 2) + cal["ymis"]
            y, a, b = yval(cal, rc), yval(cal, rc - h), yval(cal, rc + h)
            out.append({"x": xval(cal, cm), "y": y, "lo": min(a, b), "hi": max(a, b), "px": [cm, rc],
                        "px_lo": rc - h, "px_hi": rc + h,
                        "note": (note + "; " if note else "") + f"dot radius {radius:.1f} px; {cal['note']}"})
    out.sort(key=lambda d: d["x"])
    return out
