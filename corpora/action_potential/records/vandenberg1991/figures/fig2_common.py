"""Fig. 2 (p. 8): rate constants of model 3 against voltage, log y axis; open and filled symbols
(the per-voltage estimates, with standard-error bars) and two straight fitted lines per panel.

Calibration, all from the image:
- y axis: leftmost column with a long unbroken dark run; x axis: lowest long dark row.
- y ticks: short marks crossing the y axis. The two long ticks are the labelled 1000 (upper)
  and 100 (lower). The eight ticks below 1000 are 900 ... 200 (the 5th is labelled 500), the
  ticks above 1000 are 2000, 3000, ... (the 4th is labelled 5000). log10(value) is fitted
  to the rows of all these ticks and the 100 tick; the misfit is reported.
- x ticks: marks below the x axis, -70 at the y axis and 10 mV apart.
Symbols:
- open symbols: the enclosed white interior of each symbol (holes of the dark mask);
  the symbol centre is the centroid of that interior.
- filled symbols: what survives an opening of the dark mask with a disk wider than any
  line, ring or error bar; touching filled symbols one above the other are split by height.
- error bars: from the symbol's edge, the thin vertical dark run straight up and down
  along the symbol's centre column, to its end (the cap).
Lines: dark pixels left after removing symbols (dilated) and error-bar columns, between
-59 and -27 mV; two straight lines are found by RANSAC in pixel space (straight on these
axes means exponential in V). Each line is assigned to the symbol kind lying closer to it.
"""
import numpy as np
from scipy import ndimage

import importlib.util
import os

_spec = importlib.util.spec_from_file_location("hist_common", os.path.join(os.path.dirname(__file__), "hist_common.py"))
h = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h)

R_OPEN = 13  # disk radius for the opening: wider than lines (about 8 px) and rings, narrower than symbols


def calibrate(m):
    H, W = m.shape
    c0, c1 = h.y_axis_col(m, 0.35)
    r0, r1 = h.baseline_row(m, c1 + 5, 0.25)
    # y ticks: dark just left of the axis (short and long), long ones also further left
    short = m[:, c0 - 14: c0 - 3].all(axis=1)
    long_ = m[:, c0 - 28: c0 - 18].all(axis=1)
    short[r0 - 5:] = False
    ticks = h.centers(short)
    longs = [t for t in ticks if long_[int(t)]]
    if len(longs) < 2:
        raise ValueError("long ticks not found")
    t1000, t100 = sorted(longs)[:2]
    below = sorted(t for t in ticks if t1000 + 5 < t < t100 - 5)   # 900 ... 200 then minor ticks of 100?
    above = sorted((t for t in ticks if t < t1000 - 5), reverse=True)
    rows, vals = [t1000, t100], [1000.0, 100.0]
    for k, t in enumerate(below[:8]):
        rows.append(t)
        vals.append(900.0 - 100.0 * k)
    for k, t in enumerate(above):
        rows.append(t)
        vals.append(2000.0 + 1000.0 * k)
    lv = np.log10(vals)
    p = np.polyfit(rows, lv, 1)
    res = np.polyval(p, rows) - lv
    mis = float(np.max(np.abs(res)))
    off100 = float(np.polyval(p, t100) - 2.0)
    # x ticks
    band = m[r1 + 3: r1 + 15, :]
    good = band.all(axis=0)
    good[: c1 + 20] = False
    xt = h.centers(good)
    dx = float(np.median(np.diff(xt)))
    xv = [-70.0 + 10.0 * round((c - (c0 + c1) / 2.0) / dx) for c in xt]
    px = np.polyfit(xt, xv, 1)
    xmis = float(np.max(np.abs(np.polyval(px, xt) - xv)))
    return dict(c0=c0, c1=c1, r0=r0, r1=r1, py=p, ymis=mis, off100=off100, px=px, xmis=xmis,
                n_ticks=len(rows), max_val=max(vals))


def col_of(cal, v):
    a, b = cal["px"]
    return (v - b) / a


def yval(cal, row):
    return 10.0 ** float(np.polyval(cal["py"], row))


def _box(cal, m):
    box = np.zeros_like(m)
    lo_c = int(col_of(cal, -61.0))
    box[:cal["r0"] - 8, lo_c:] = True
    return box


def symbols(m, cal):
    box = _box(cal, m)
    yy, xx = np.mgrid[-R_OPEN:R_OPEN + 1, -R_OPEN:R_OPEN + 1]
    disk = xx ** 2 + yy ** 2 <= R_OPEN ** 2
    filled = ndimage.binary_opening(m & box, structure=disk)
    holes = ndimage.binary_fill_holes(m) & ~m & box
    out = []
    # an error bar crossing an open symbol splits its interior in two: join holes a few px apart
    holes = ndimage.binary_closing(holes, structure=np.ones((1, 15), bool))
    lab, n = ndimage.label(holes)
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        area = int((lab[sl] == k).sum())
        if area < 150 or ww < 12 or hh < 12 or ww > 120 or hh > 120:
            continue
        r, c = ndimage.center_of_mass(lab == k)
        out.append({"kind": "open", "row": float(r), "col": float(c), "h": hh + 16.0, "w": ww + 16.0,
                    "top": sl[0].start - 8, "bot": sl[0].stop + 8})
    opens = list(out)
    lab, n = ndimage.label(filled)
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if ww < 25 or ww > 140:
            continue
        rc, cc = ndimage.center_of_mass(lab == k)
        # a thick corner of an open symbol (outline plus bar cap) is not a filled symbol
        if any(abs(cc - o["col"]) < o["w"] / 2 and o["top"] - o["h"] / 2 <= rc <= o["bot"] + o["h"] / 2 - 4
               for o in opens):
            continue
        nsplit = max(1, int(round(hh / (ww * 1.0))))
        sub = (lab[sl] == k)
        for j in range(nsplit):
            a = int(j * hh / nsplit)
            b = int((j + 1) * hh / nsplit)
            part = np.zeros_like(lab, dtype=bool)
            part[sl[0].start + a: sl[0].start + b, sl[1]] = sub[a:b]
            r, c = ndimage.center_of_mass(part)
            out.append({"kind": "filled", "row": float(r), "col": float(c), "h": float(b - a), "w": float(ww),
                        "top": sl[0].start + a, "bot": sl[0].start + b, "split": nsplit})
    return out


def error_bar(m, s, symbols_all):
    """Rows of the ends of the error bar above and below a symbol, or None if none sticks out."""
    c = int(round(s["col"]))
    strip = m[:, c - 3: c + 4].any(axis=1)

    def run(start, step):
        r, last = start, None
        gap = 0
        while 0 <= r < len(strip) and gap <= 2:
            if strip[r]:
                last = r
                gap = 0
            else:
                gap += 1
            r += step
        return last

    up = run(int(s["top"]) - 1, -1)
    dn = run(int(s["bot"]) + 1, 1)
    # a bar must be thin: the column a little to the side must be white along its middle
    def thin(r_a, r_b):
        if r_a is None or r_b is None or abs(r_b - r_a) < 5:
            return False
        lo, hi = sorted((r_a, r_b))
        if hi - lo <= 12:
            return True
        side = m[lo + 3: hi - 3, c + 14: c + 18].mean()
        return side < 0.5
    def touches_other(r_a, r_b):
        """The run reaches another symbol in the same column: the bar may be that symbol's."""
        lo, hi = sorted((r_a, r_b))
        for o in symbols_all:
            if o is s or abs(o["col"] - s["col"]) > s["w"] / 2:
                continue
            if o["top"] - 6 <= hi and o["bot"] + 6 >= lo:
                return True
        return False

    hi_row = up if up is not None and thin(up, int(s["top"])) and not touches_other(up, int(s["top"])) else None
    lo_row = dn if dn is not None and thin(int(s["bot"]), dn) and not touches_other(int(s["bot"]), dn) else None
    return hi_row, lo_row


def read_symbols(image, kind):
    m = h.dark_mask(image, 128)
    cal = calibrate(m)
    syms = symbols(m, cal)
    out = []
    slope = abs(cal["py"][0])
    for s in syms:
        if s["kind"] != kind:
            continue
        x = float(np.polyval(cal["px"], s["col"]))
        y = yval(cal, s["row"])
        # interval: centre uncertainty a sixth of the symbol height (triangle centroid vs box
        # centre), 3 px for the outline, and the calibration misfit, in log10 units
        dlog = slope * (s["h"] / 6.0 + 3.0) + cal["ymis"]
        rec = {"x": x, "y": y, "lo": y / 10 ** dlog, "hi": y * 10 ** dlog, "px": [s["col"], s["row"]],
               "note": f"{kind} symbol; y misfit {cal['ymis']:.4f} decades over {cal['n_ticks']} ticks"}
        if s.get("split", 1) > 1:
            rec["note"] += f"; one of {s['split']} touching symbols split by height"
            rec["hi"] = y * 10 ** (dlog + slope * s["h"] / 4)
            rec["lo"] = y / 10 ** (dlog + slope * s["h"] / 4)
        hr, lr = error_bar(m, s, syms)
        if hr is not None or lr is not None:
            e = slope * 4 + cal["ymis"]
            top = hr if hr is not None else s["row"]
            bot = lr if lr is not None else s["row"]
            if hr is None:
                top = 2 * s["row"] - bot   # hidden upper end: mirror of the lower
            if lr is None:
                bot = 2 * s["row"] - top
            rec["bar_hi"] = yval(cal, top)
            rec["bar_lo"] = yval(cal, bot)
            rec["bar_hi_outer"] = rec["bar_hi"] * 10 ** e
            rec["bar_lo_outer"] = rec["bar_lo"] / 10 ** e
            rec["px_lo"] = float(top)
            rec["px_hi"] = float(bot)
            rec["note"] += "; error bar read" + ("" if hr is not None and lr is not None else
                                                 " (one end hidden in the symbol; taken as the mirror of the other)")
        else:
            rec["note"] += "; no error bar outside the symbol (SE smaller than the symbol)"
        out.append(rec)
    return sorted(out, key=lambda r: (r["x"], -r["y"]))


def _ransac(pts, n_iter=3000, tol=4.0, seed=0):
    rng = np.random.default_rng(seed)
    best, best_in = None, None
    for _ in range(n_iter):
        i, j = rng.choice(len(pts), 2, replace=False)
        (c1, r1), (c2, r2) = pts[i], pts[j]
        if abs(c2 - c1) < 100:
            continue
        a = (r2 - r1) / (c2 - c1)
        b = r1 - a * c1
        d = np.abs(pts[:, 1] - (a * pts[:, 0] + b))
        inl = d < tol
        if best_in is None or inl.sum() > best_in.sum():
            best, best_in = (a, b), inl
    a, b = np.polyfit(pts[best_in, 0], pts[best_in, 1], 1)
    return a, b, best_in


def read_line(image, kind, at):
    m = h.dark_mask(image, 128)
    cal = calibrate(m)
    syms = symbols(m, cal)
    work = m & _box(cal, m)
    lo_c, hi_c = int(col_of(cal, -59.0)), int(col_of(cal, -27.0))
    work[:, :lo_c] = False
    work[:, hi_c:] = False
    for s in syms:
        r, c = int(s["row"]), int(s["col"])
        hh = int(s["h"] / 2 + 10)
        ww = int(s["w"] / 2 + 10)
        work[max(r - hh, 0): r + hh, max(c - ww, 0): c + ww] = False
        work[:, c - 6: c + 7] = False   # error bars
    rr, cc = np.nonzero(work)
    pts = np.column_stack([cc, rr]).astype(float)
    a1, b1, in1 = _ransac(pts)
    rest = pts[~in1]
    a2, b2, in2 = _ransac(rest, seed=1)
    lines = [(a1, b1, pts[in1]), (a2, b2, rest[in2])]
    mine = [s for s in syms if s["kind"] == kind]
    other = [s for s in syms if s["kind"] != kind]

    def dist(line, ss):
        a, b, _ = line
        return np.mean([abs(s["row"] - (a * s["col"] + b)) for s in ss]) if ss else np.inf

    # the line closer to this kind's symbols than the other line is
    d = [dist(L, mine) - dist(L, other) for L in lines]
    a, b, inl = lines[int(np.argmin(d))]
    resid = inl[:, 1] - (a * inl[:, 0] + b)
    spread = float(np.std(resid))
    slope = abs(cal["py"][0])
    out = []
    for xv in at:
        c = col_of(cal, float(xv))
        r = a * c + b
        y = yval(cal, r)
        dlog = slope * (2 * spread + 1.0) + cal["ymis"] + abs(cal["px"][0]) * 0
        out.append({"x": float(xv), "y": y, "lo": y / 10 ** dlog, "hi": y * 10 ** dlog, "px": [float(c), float(r)],
                    "note": f"straight line fitted to {len(inl)} line pixels (RANSAC), pixel scatter {spread:.2f} px; "
                            f"assigned to the {kind} symbols; y misfit {cal['ymis']:.4f} decades"})
    return out
