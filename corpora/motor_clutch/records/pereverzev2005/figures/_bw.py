"""Shared reading code for the black-and-white figures of pereverzev2005 (Figs. 3, 4 and 5).

Each reading file in this directory is a small stub naming one panel, one series and the
printed axis labels, and calls `read_spec` here. The stubs pin this file by its SHA-256, so a
change here forces each stub to be re-checked.

Everything is found in the image:
  axes      the y spine is the leftmost long dark vertical line, the x spine the lowest long dark
            horizontal line. Tick marks are the short dark strokes sticking out of a spine (left of
            the y spine, below the x spine). The ticks are matched in order to the printed labels
            given in the stub (the only values typed in); a straight-line fit of pixel against value
            gives the calibration, and its largest residual (at least half a pixel) is the misfit.
  markers   the dark mask with the spines removed. Filled markers are what survives a morphological
            opening by a disc of about a third of the marker size (lines and the outlines of open
            markers are thinner). Open markers are the regions that survive the same opening after
            holes are filled, less the filled markers. Shape from the fill of the bounding box:
            square > 0.86, circle 0.64-0.86, triangle < 0.64. Two touching markers (a blob much
            larger than the typical marker) are split at the peaks of the distance transform.
            The value is the bounding-box centre. Error bars are the thin dark stems leaving the
            marker's top and bottom edges along its centre column; the end is the middle of the
            cap (the wide stroke ending the stem).
  curves    the dark mask with the spines and the (dilated) markers removed; per column, the dark
            runs; a curve is followed from a seed point given in the stub (which curve is meant is a
            reading choice), keeping in each column the run nearest the previous one and bridging
            gaps (dashes, markers, crossings) of up to `gap` columns. Runs thicker or thinner than
            the stub's `thick` range are skipped (thin against thick lines in Fig. 4).
  peaks     the curve traced over an x range; its highest point (largest value) is the peak; the
            reading returns the peak's x position as its value (the reading's own x is the label
            of the panel given in `at`).

Intervals (95%): half the line thickness (or 1.5 px for a marker centre, plus a sixth of the
marker height for triangles, whose plotted point may be the centroid or the box centre), plus
the calibration misfit, plus one pixel, plus the curve's slope times the x misfit; a value
interpolated across a gap is widened by the change over the gap.
"""
import numpy as np
from scipy import ndimage as ndi

# ---------------------------------------------------------------------------- basics


def dark(img, thr=128):
    return img.astype(float).mean(axis=2) < thr


def _groups(idx, gap=1):
    idx = np.asarray(sorted(idx))
    if len(idx) == 0:
        return []
    cut = np.where(np.diff(idx) > gap)[0] + 1
    return [g for g in np.split(idx, cut) if len(g)]


def _longest(v, gap=2):
    on = np.where(v)[0]
    best = (0, 0)
    for g in _groups(on, gap):
        n = int(g[-1] - g[0] + 1)
        if n > best[0]:
            best = (n, int(g[0]))
    return best


def _disc(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


# ---------------------------------------------------------------------------- axes


def find_spines(m, vfrac=0.45, hfrac=0.45):
    H, W = m.shape
    vc = [(c,) + _longest(m[:, c]) for c in range(W)]
    vc = [t for t in vc if t[1] >= vfrac * H]
    hr = [(r,) + _longest(m[r, :]) for r in range(H)]
    hr = [t for t in hr if t[1] >= hfrac * W]
    if not vc or not hr:
        raise ValueError("axis spines not found")
    g = _groups([t[0] for t in vc])[0]                 # leftmost vertical line
    info = {t[0]: t for t in vc}
    n, s = max((info[c][1], info[c][2]) for c in g)
    left = {"c0": int(g[0]), "c1": int(g[-1]), "r0": s, "r1": s + n - 1}
    g = _groups([t[0] for t in hr])[-1]                # lowest horizontal line
    info = {t[0]: t for t in hr}
    n, s = max((info[r][1], info[r][2]) for r in g)
    bottom = {"r0": int(g[0]), "r1": int(g[-1]), "c0": s, "c1": s + n - 1}
    return {"left": left, "bottom": bottom}


def find_ticks(m, sp, which, min_len, max_len=200):
    out = []
    if which == "y":
        s = sp["left"]
        runs = {}
        for r in range(max(s["r0"] - 4, 0), min(s["r1"] + 5, m.shape[0])):
            n, k = 0, s["c0"] - 1
            while k >= 0 and m[r, k]:
                n += 1
                k -= 1
            runs[r] = n
    else:
        s = sp["bottom"]
        runs = {}
        for c in range(max(s["c0"] - 4, 0), m.shape[1]):      # to the edge: a line on the axis can cut it
            n, k = 0, s["r1"] + 1
            while k < m.shape[0] and m[k, c]:
                n += 1
                k += 1
            runs[c] = n
    good = [p for p, n in runs.items() if min_len <= n <= max_len]
    for g in _groups(good):
        if len(g) > 30:
            continue
        out.append((g[0] + g[-1]) / 2.0 + 0.5)
    return out


def fit_axis(pix, labels):
    """Match the ticks to the labels in order; with more ticks than labels (a stroke of a curve or
    marker taken for a tick), the subset with the best straight-line fit."""
    from itertools import combinations

    vals = np.array(labels, float)
    pix = sorted(pix)
    if len(pix) < len(vals) or len(pix) > len(vals) + 3:
        raise ValueError(f"found {len(pix)} ticks for {len(vals)} labels: {[round(p, 1) for p in pix]}")
    best = None
    for sub in combinations(pix, len(vals)):
        p = np.array(sub)
        b, a = np.polyfit(vals, p, 1)
        res = float(np.max(np.abs(p - (a + b * vals))))
        if best is None or res < best[0]:
            best = (res, a, b)
    res, a, b = best
    return {"a": float(a), "b": float(b), "misfit": max(res, 0.5), "n": len(vals)}


def to_px(ax, v):
    return ax["a"] + ax["b"] * v


def to_val(ax, p):
    return (p - ax["a"]) / ax["b"]


def calibrate(img, spec):
    m = dark(img, spec.get("thr", 128))
    sp = find_spines(m, spec.get("vfrac", 0.45), spec.get("hfrac", 0.45))
    xt = find_ticks(m, sp, "x", spec.get("tick_min", 8))
    yt = find_ticks(m, sp, "y", spec.get("tick_min", 8))
    # labels: x left to right; y top to bottom (pixel order)
    xa = fit_axis(xt, spec["x"])
    ya = fit_axis(yt, spec["y"])
    return m, sp, xa, ya


def _strip_spines(m, sp, pad=2):
    m = m.copy()
    L, B = sp["left"], sp["bottom"]
    m[:, max(L["c0"] - pad, 0):L["c1"] + pad + 1] = False
    m[max(B["r0"] - pad, 0):B["r1"] + pad + 1, :] = False
    return m


def _inbox(m, sp, spec):
    keep = np.zeros_like(m)
    L, B = sp["left"], sp["bottom"]
    keep[:B["r0"], L["c1"] + 1:] = True
    for (a, b, c, d) in spec.get("blank", []):
        keep[b:d, a:c] = False
    return m & keep


# ---------------------------------------------------------------------------- markers


def find_markers(m, sp, spec):
    """All markers in the box: list of dicts (cx, cy, w, h, fill, shape, note)."""
    size = spec["marker"]                        # typical marker size in pixels (stub)
    r = max(2, int(round(size * spec.get("open_frac", 0.3))))
    mm = _inbox(_strip_spines(m, sp), sp, spec)
    filled = ndi.binary_opening(mm, structure=_disc(r))
    # fill only holes of a marker's size (lines crossing each other enclose larger regions)
    holes = ndi.binary_fill_holes(mm) & ~mm
    lab, n = ndi.label(holes)
    keep = np.zeros(n + 1, bool)
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        keep[i] = max(h, w) <= 1.05 * size
    allm = ndi.binary_opening(mm | keep[lab], structure=_disc(r))
    openm = allm & ~ndi.binary_dilation(filled, iterations=3)
    openm = ndi.binary_opening(openm, structure=_disc(max(2, r // 2)))
    out = []
    for kind, mask in (("filled", filled), ("open", openm)):
        lab, n = ndi.label(mask)
        for i in range(1, n + 1):
            rr, cc = np.where(lab == i)
            if len(rr) < 0.15 * size * size:
                continue
            h = rr.max() - rr.min() + 1
            w = cc.max() - cc.min() + 1
            if max(h, w) > 1.45 * size:
                out.extend(_split(rr, cc, kind, size))
                continue
            if min(h, w) < 0.6 * size:      # a fragment (a lens between a line and an outline)
                continue
            out.append(_describe(rr, cc, kind, ""))
    return out


def _describe(rr, cc, kind, note):
    h = rr.max() - rr.min() + 1
    w = cc.max() - cc.min() + 1
    fillr = len(rr) / float(h * w)

    def width_at(frac):
        row = rr.min() + int(round(frac * (h - 1)))
        cs = cc[rr == row]
        return float(cs.max() - cs.min() + 1) if len(cs) else 0.0

    # a triangle (apex up) is narrow near its top and wide near its base; a circle is narrow near
    # both ends; a square is as wide near its top as at its middle
    taper = width_at(0.25) / max(width_at(0.75), 1.0)
    edge = width_at(0.12) / max(width_at(0.5), 1.0)
    if taper < 0.72:
        shape = "triangle"
    elif edge > 0.86:
        shape = "square"
    else:
        shape = "circle"
    return {"cx": (cc.min() + cc.max() + 1) / 2.0, "cy": (rr.min() + rr.max() + 1) / 2.0, "w": int(w), "h": int(h),
            "fill": kind, "shape": shape, "ratio": fillr, "note": note,
            "top": int(rr.min()), "bottom": int(rr.max())}


def _split(rr, cc, kind, size):
    sub = np.zeros((rr.max() - rr.min() + 3, cc.max() - cc.min() + 3), bool)
    sub[rr - rr.min() + 1, cc - cc.min() + 1] = True
    dt = ndi.distance_transform_edt(sub)
    peaks = (dt == ndi.maximum_filter(dt, size=max(3, int(size * 0.6)))) & (dt > 0.3 * size)
    lab, n = ndi.label(peaks)
    cen = ndi.center_of_mass(peaks, lab, range(1, n + 1)) if n else []
    if len(cen) < 2:
        return [_describe(rr, cc, kind, "touching markers not split")]
    pr, pc = np.where(sub)
    d = np.array([[(pr - a) ** 2 + (pc - b) ** 2 for a, b in cen]])[0]
    owner = np.argmin(d, axis=0)
    out = []
    for j in range(len(cen)):
        k = owner == j
        if k.sum() < 0.15 * size * size:
            continue
        out.append(_describe(pr[k] + rr.min() - 1, pc[k] + cc.min() - 1, kind, "split from touching markers"))
    return out


def find_open_squares(m, sp, spec):
    """Open squares by matching a square outline (Fig. 5, where thick curves run through the markers
    and break the blob analysis): for each side length near spec['marker'], the fraction of the
    outline that is dark and the fraction of the inside that is dark, at every top-left position.
    A square is a local best with at least `ring_min` of its outline dark and at most `inner_max` of
    its inside (lines may cross it)."""
    from scipy.signal import fftconvolve

    mm = _inbox(_strip_spines(m, sp), sp, spec).astype(float)
    th = spec.get("outline", 6)
    s0 = spec["marker"]
    H, W = mm.shape
    best = np.zeros((H, W))
    best_s = np.zeros((H, W), int)
    for s in range(s0 - 8, s0 + 9, 2):
        ring = np.ones((s, s))
        ring[th:-th, th:-th] = 0
        inner = np.zeros((s, s))
        inner[th + 3:-th - 3, th + 3:-th - 3] = 1
        rs = fftconvolve(mm, ring[::-1, ::-1], mode="full")[s - 1:s - 1 + H, s - 1:s - 1 + W] / ring.sum()
        ins = fftconvolve(mm, inner[::-1, ::-1], mode="full")[s - 1:s - 1 + H, s - 1:s - 1 + W] / inner.sum()
        score = np.where(ins <= spec.get("inner_max", 0.4), rs, 0.0)
        better = score > best
        best[better] = score[better]
        best_s[better] = s
    peaks = (best == ndi.maximum_filter(best, size=int(0.7 * s0))) & (best >= spec.get("ring_min", 0.8))
    out = []
    kept = []
    for r, c in sorted(zip(*np.where(peaks)), key=lambda t: -best[t[0], t[1]]):
        if any((r - a) ** 2 + (c - b) ** 2 < (0.6 * s0) ** 2 for a, b in kept):
            continue                                   # a plateau of equal scores: one square
        kept.append((r, c))
        s = int(best_s[r, c])
        out.append({"cx": c + s / 2.0, "cy": r + s / 2.0, "w": s, "h": s, "fill": "open", "shape": "square",
                    "ratio": float(best[r, c]), "note": f"outline {100 * best[r, c]:.0f}% dark",
                    "top": int(r), "bottom": int(r + s - 1)})
    return out


def _stem_end(m, col, start, step, size):
    """Walk along the column from a marker edge through the bar's stem to its cap, the first wide
    stroke (at least `0.45 x marker size` wide and centred on the column); return the middle row of
    the cap, or None when the walk ends without one (no bar, or a curve hides it)."""
    H, W = m.shape
    c = int(round(col))
    band = range(c - 2, c + 3)
    r, gap = start, 0
    cap = []
    while 0 <= r < H and gap <= 3:
        hit = [k for k in band if 0 <= k < W and m[r, k]]
        if hit:
            gap = 0
            a = hit[0]
            while a - 1 >= 0 and m[r, a - 1] and c - a < size:
                a -= 1
            b = hit[-1]
            while b + 1 < W and m[r, b + 1] and b - c < size:
                b += 1
            wide = (b - a + 1) >= 0.45 * size and abs((a + b) / 2.0 - c) < 0.25 * size
            if wide:
                cap.append(r)
            elif cap:
                break                                   # past the cap
        else:
            gap += 1
            if cap:
                break
        r += step
    if not cap or abs(cap[0] - start) < 4:
        return None
    return (cap[0] + cap[-1]) / 2.0


def read_markers(img, at, spec):
    m, sp, xa, ya = calibrate(img, spec)
    if spec.get("squares"):
        found = find_open_squares(m, sp, spec)
    else:
        found = [d for d in find_markers(m, sp, spec)
                 if d["fill"] == spec["fill"] and (spec.get("shape") in (None, d["shape"]))]
    found.sort(key=lambda d: d["cx"])
    nm = _strip_spines(m, sp)
    out = []
    for d in found:
        e = 1.5 + ya["misfit"] + 1.0 + (d["h"] / 6.0 if d["shape"] == "triangle" else 0.0)
        y = to_val(ya, d["cy"])
        a1, a2 = to_val(ya, d["cy"] - e), to_val(ya, d["cy"] + e)
        row = {"x": to_val(xa, d["cx"]), "y": y, "lo": min(a1, a2), "hi": max(a1, a2), "px": [d["cx"], d["cy"]],
               "note": f"{d['fill']} {d['shape']} (box fill {d['ratio']:.2f}, {d['w']}x{d['h']} px)"
                       f"{'; ' + d['note'] if d['note'] else ''}; x misfit {xa['misfit']:.1f} px, "
                       f"y misfit {ya['misfit']:.1f} px"}
        if spec.get("error_bars"):
            up = _stem_end(nm, d["cx"], d["top"] - 1, -1, spec["marker"])
            dn = _stem_end(nm, d["cx"], d["bottom"] + 1, +1, spec["marker"])
            c = int(round(d["cx"]))
            stem_out = any(nm[r, k] for r in list(range(d["top"] - 8, d["top"] - 2)) + list(range(d["bottom"] + 3, d["bottom"] + 9))
                           for k in range(c - 2, c + 3) if 0 <= r < nm.shape[0] and 0 <= k < nm.shape[1])
            if up is None and dn is None and stem_out:
                row["note"] += "; error bar ends not found (a curve runs along the bar): no bar read"
            elif up is None and dn is None:
                hi_v, lo_v = to_val(ya, d["top"]), to_val(ya, d["bottom"])
                row.update({"bar_lo": min(lo_v, hi_v), "bar_hi": max(lo_v, hi_v),
                            "bar_lo_outer": min(lo_v, hi_v), "bar_hi_outer": max(lo_v, hi_v)})
                row["note"] += "; error bar hidden inside the marker: at most the marker"
            else:
                if up is None:
                    up = d["cy"] - (dn - d["cy"])
                    row["note"] += "; upper bar end not found: mirrored from the lower"
                if dn is None:
                    dn = d["cy"] + (d["cy"] - up)
                    row["note"] += "; lower bar end hidden: mirrored from the upper"
                v_up, v_dn = to_val(ya, up), to_val(ya, dn)
                pp = (2.5 + ya["misfit"]) / abs(ya["b"])
                lo_v, hi_v = min(v_up, v_dn), max(v_up, v_dn)
                row.update({"bar_lo": lo_v, "bar_hi": hi_v, "bar_lo_outer": lo_v - pp, "bar_hi_outer": hi_v + pp,
                            "px_lo": up, "px_hi": dn})
                row["note"] += "; error bar ends read along the marker's column"
        out.append(row)
    return out


# ---------------------------------------------------------------------------- curves


def _column_runs(m, c):
    on = np.where(m[:, c])[0]
    return [((g[0] + g[-1] + 1) / 2.0, int(g[-1] - g[0] + 1)) for g in _groups(on)]


def trace(img, spec):
    m, sp, xa, ya = calibrate(img, spec)
    mm = _inbox(_strip_spines(m, sp, pad=spec.get("spine_pad", 2)), sp, spec)
    if spec.get("marker"):
        mk = np.zeros_like(mm)
        for d in (find_open_squares(m, sp, spec) if spec.get("squares") else find_markers(m, sp, spec)):
            r0, r1 = int(d["cy"] - d["h"] / 2), int(d["cy"] + d["h"] / 2)
            c0, c1 = int(d["cx"] - d["w"] / 2), int(d["cx"] + d["w"] / 2)
            mk[max(r0, 0):r1 + 1, max(c0, 0):c1 + 1] = True
        mm &= ~ndi.binary_dilation(mk, iterations=spec.get("marker_pad", 6))
    tmin, tmax = spec.get("thick", (1, 10 ** 6))
    sx, sy = spec["seed"]                         # in axis values
    c_seed = int(round(to_px(xa, sx)))
    r_prev = to_px(ya, sy)
    W = mm.shape[1]
    lo_c = int(to_px(xa, spec["x_range"][0])) if spec.get("x_range") else sp["left"]["c1"] + 1
    hi_c = int(to_px(xa, spec["x_range"][1])) if spec.get("x_range") else W - 1
    lo_c, hi_c = max(lo_c, sp["left"]["c1"] + 1), min(hi_c, W - 1)
    gap_max = spec.get("gap", 40)
    jump = spec.get("jump", 25)
    tr = {}
    for direction in (1, -1):
        hist = []                                  # accepted (column, centre), most recent last
        miss = 0
        c = c_seed if direction == 1 else c_seed - 1
        while lo_c <= c <= hi_c and miss <= gap_max:
            # predict the centre by extending the line through the last accepted columns
            if not hist:
                pred = r_prev
            elif len(hist) < 6:
                pred = hist[-1][1]
            else:
                (ca, ra), (cb, rb) = hist[-6], hist[-1]
                pred = rb + (rb - ra) / float(cb - ca) * (c - cb)
            runs = [t for t in _column_runs(mm, c) if tmin <= t[1] <= tmax or (t[1] > tmax and spec.get("steep_ok"))]
            best = min(runs, key=lambda t: abs(t[0] - pred)) if runs else None
            allow = (spec.get("seed_jump", 60) if not hist else jump) + best[1] / 2.0 if best else 0.0
            if best is not None and abs(best[0] - pred) <= allow + spec.get("miss_slack", 0.5) * miss:
                tr[c] = best
                hist.append((c, best[0]))
                miss = 0
            else:
                miss += 1
            c += direction
    return tr, xa, ya


def read_curve(img, at, spec):
    """A curve may be traced in segments (each with its own seed and x range), where crossings with
    other curves or crowded markers break it; each x is read from the segment whose range holds it."""
    if not spec.get("segments"):
        return _read_curve(img, at, spec)
    out = []
    for x in at:
        seg = next((s for s in spec["segments"] if s["x_range"][0] <= x <= s["x_range"][1]), None)
        if seg is None:
            out.append({"x": float(x), "y": None, "note": "outside every traced segment"})
            continue
        out.extend(_read_curve(img, [x], dict(spec, **seg)))
    return out


def _read_curve(img, at, spec):
    tr, xa, ya = trace(img, spec)
    if not tr:
        return [{"x": float(x), "y": None, "note": "curve not found"} for x in at]
    thick = float(np.median([t[1] for t in tr.values()]))
    cols = np.array(sorted(tr))
    out = []
    for x in at:
        col = to_px(xa, x)
        ci = int(np.floor(col))
        near = [c for c in range(ci - 2, ci + 3) if c in tr]
        extra = 0.0
        if near:
            cen = float(np.mean([tr[c][0] for c in near]))
            L = float(max(tr[c][1] for c in near))
        else:
            left = cols[cols < ci]
            right = cols[cols > ci]
            if len(left) == 0 or len(right) == 0 or right[0] - left[-1] > spec.get("interp_max", 80):
                out.append({"x": float(x), "y": None, "note": "no pixel of this curve near this x (gap or outside)"})
                continue
            a, b = int(left[-1]), int(right[0])
            t = (col - a) / float(b - a)
            cen = (1 - t) * tr[a][0] + t * tr[b][0]
            L = max(tr[a][1], tr[b][1])
            extra = 0.5 * abs(tr[b][0] - tr[a][0])
        half = 0.5 * thick + 0.5 * max(L - thick, 0.0) + ya["misfit"] + 1.0 + extra
        cl = [c for c in range(ci - 6, ci + 7) if c in tr]
        if len(cl) > 2:
            slope = float(np.max(np.abs(np.diff([tr[c][0] for c in cl]))))
            half += slope * xa["misfit"]
        y = to_val(ya, cen)
        a1, a2 = to_val(ya, cen - half), to_val(ya, cen + half)
        out.append({"x": float(x), "y": y, "lo": min(a1, a2), "hi": max(a1, a2), "px": [col, cen],
                    "px_lo": cen - half, "px_hi": cen + half,
                    "note": f"line {thick:.0f} px, run {L:.0f} px{', interpolated across a gap' if extra else ''}; "
                            f"x misfit {xa['misfit']:.1f} px ({xa['n']} ticks), y misfit {ya['misfit']:.1f} px ({ya['n']} ticks)"})
    return out


def read_peak(img, at, spec):
    """The x position of the curve's highest point over spec['x_range'], as the value at x = at[0]."""
    tr, xa, ya = trace(img, spec)
    if not tr:
        return [{"x": float(at[0]), "y": None, "note": "curve not found"}]
    cols = sorted(tr)
    top_row = min(tr[c][0] - tr[c][1] / 2.0 for c in cols)       # upper edge of the line at its highest
    thick = float(np.median([tr[c][1] for c in cols]))
    # columns whose upper edge is within one pixel of the highest: the flat top of the peak
    flat = [c for c in cols if tr[c][0] - tr[c][1] / 2.0 <= top_row + 1.0]
    c0, c1 = min(flat), max(flat)
    cen = (c0 + c1 + 1) / 2.0
    # the peak lies within the columns where the line's upper edge is within `peak_tol` pixels of
    # the top (how well an edge is resolved), extended over any columns hidden next to them
    tol = spec.get("peak_tol", 2.0)
    near = [c for c in cols if tr[c][0] - tr[c][1] / 2.0 <= top_row + tol]
    a, b = min(near), max(near)
    while a - 1 >= cols[0] and (a - 1) not in tr:
        a -= 1
    while b + 1 <= cols[-1] and (b + 1) not in tr:
        b += 1
    v = to_val(xa, cen)
    lo, hi = sorted([to_val(xa, a - xa["misfit"] - 1.0), to_val(xa, b + 1 + xa["misfit"] + 1.0)])
    lo, hi = min(lo, v), max(hi, v)
    gaps = [c for c in range(a, b + 1) if c not in tr]
    return [{"x": float(at[0]), "y": v, "lo": lo, "hi": hi, "px": [cen, top_row + thick / 2.0],
             "note": f"highest point of the traced line (flat over {c1 - c0 + 1} px; within {tol:g} px "
                     f"of the top over {b - a + 1} px{f', {len(gaps)} of them hidden by markers' if gaps else ''}); "
                     f"x misfit {xa['misfit']:.1f} px ({xa['n']} ticks)"}]


def read_spec(image, at, spec):
    kind = spec["kind"]
    if kind == "markers":
        return read_markers(image, at, spec)
    if kind == "curve":
        return read_curve(image, at, spec)
    if kind == "peak":
        return read_peak(image, at, spec)
    raise ValueError(kind)
