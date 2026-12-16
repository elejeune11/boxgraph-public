"""Fig. 1 right-hand column (p. 2), rendered at 1800 dpi: membrane current records A, B, C and
the corrected ionic currents A*, B* (dashed and solid) of axon 25 at 5 degC.

There are no axes. Everything is calibrated from marks found in the image:
  time: the time bar at the bottom (the row with the longest unbroken run in the lowest tenth)
        and the ticks standing up from it, labelled 0, 1, 2, 3, 4 msec from the left;
  current: each record has its own vertical scale bar at the right (the column with the
        longest unbroken vertical run in that record's band of rows), labelled 1 mA/cm2 for
        A, B and A*/B* and 0.5 mA/cm2 for C; its length is the distance between the centres
        of its end caps. Zero for a record is the short flat stroke drawn before t = 0
        (traced from its own seed; its median row). Inward current is drawn upward
        (legend) and read as positive, as the paper prints it (1.4 mA/cm2).
A reading supplies seeds (rough pixel positions in the crop) on the flat stroke and on the
trace, and the printed time positions to read.
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C

# record -> (band of rows in the crop holding its scale bar, value of the bar as labelled)
BANDS = {"A": ((0, 1500), 1.0), "B": ((1500, 3400), 1.0), "C": ((3400, 4700), 0.5), "S": ((4700, 6300), 1.0)}


def _runs(v):
    x = np.concatenate(([0], v.astype(np.int8), [0]))
    dx = np.diff(x)
    return list(zip(np.nonzero(dx == 1)[0], np.nonzero(dx == -1)[0]))


def _longest(v):
    return max((b - a for a, b in _runs(v)), default=0)


def setup(image, rec, zero_seed):
    fr = C.Frame(image)
    d = fr.dark
    Hh, W = d.shape
    # time bar
    lo = int(0.9 * Hh)
    rl = np.array([_longest(d[r]) for r in range(lo, Hh)])
    tb = int(np.argmax(rl)) + lo
    band = [r for r in range(tb - 20, tb + 21) if r < Hh and _longest(d[r]) > 0.5 * rl.max()]
    r0 = min(band)
    a, b = max(_runs(d[tb]), key=lambda q: q[1] - q[0])
    xt = [c for c in range(a, b) if d[r0 - 25:r0, c].all()]
    xg = sorted(float(np.mean(g)) for g in C.group(xt) if len(g) <= 60)
    if len(xg) != 5:
        raise ValueError("%d time ticks: %s" % (len(xg), xg))
    ax, bx, misx = C.fit(np.array(xg), np.arange(5) * 1.0)
    # scale bar of this record: longest vertical run in its band, right third of the crop
    (b0, b1), bar_value = BANDS[rec]
    best = None
    for c in range(2 * W // 3, W):
        rr = [(s, e) for s, e in _runs(d[b0:b1, c])]
        if rr:
            s, e = max(rr, key=lambda q: q[1] - q[0])
            if best is None or e - s > best[0]:
                best = (e - s, c, s + b0, e + b0)
    _, bcol, s, e = best
    width = np.median([_longest(d[r, bcol - 60:bcol + 60]) for r in range((s + e) // 2 - 20, (s + e) // 2 + 20)])
    caps = [r for r in range(s - 5, e + 5) if _longest(d[r, bcol - 80:bcol + 80]) > 2.5 * width]
    groups = C.group(caps)
    top, bot = groups[0], groups[-1]
    r_top, r_bot = float(np.mean(top)) + 0.5, float(np.mean(bot)) + 0.5
    cap_sd = 0.25 * (len(top) + len(bot))
    # zero: the flat stroke before t = 0
    zp = C.trace(d, zero_seed, max_gap=4)
    zrows = np.array([zp[k][0] for k in sorted(zp) if k < xg[0]])
    n = len(zrows)
    zrows = zrows[n // 10: n - n // 10] if n > 10 else zrows
    z = float(np.median(zrows))
    z_sd = float(np.std(zrows))
    ay = -bar_value / (r_bot - r_top)
    by = -ay * z
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": cap_sd + 2 * z_sd + 1.0,
           "xticks": list(zip(xg, range(5))), "bar": (bcol, r_top, r_bot), "zero_row": z}
    return fr, cal


def read(image, at, rec, zero_seed, seed, note, max_gap=10):
    fr, cal = setup(image, rec, zero_seed)
    out = H.trace_reading(cal, fr, seed, at, "%s; scale bar %.0f px, zero row %.1f, time ticks misfit %.1f px"
                          % (note, cal["bar"][2] - cal["bar"][1], cal["zero_row"], cal["misx"]), max_gap=max_gap)
    return H.finish(fr, out)


def read_dashed(image, at, rec, zero_seed, seed, note, max_gap=60):
    """A dashed curve: traced across the gaps between dashes; a position that falls in a gap
    is read from the straight line through the ends of the two dashes beside it, and its
    interval widened by the deviation of the dashes from that chord."""
    fr, cal = setup(image, rec, zero_seed)
    d = fr.dark
    path = C.trace(d, seed, max_gap=max_gap)
    cols = sorted(path)
    out = []
    for x in at:
        c = (x - cal["bx"]) / cal["ax"]
        ci = int(round(c))
        if ci in path:
            r, half, amb = path[ci]
            extra = half if amb else 2.0
            how = "on a dash" + ("; ambiguous (curves merge here)" if amb else "")
        else:
            left = [k for k in cols if k < ci]
            right = [k for k in cols if k > ci]
            if not left or not right:
                out.append({"x": float(x), "y": None, "note": note + "; the trace does not reach this column"})
                continue
            cl, cr = left[-1], right[0]
            if cr - cl > max_gap:
                out.append({"x": float(x), "y": None, "note": note + "; gap too wide"})
                continue
            rl, rr = path[cl][0], path[cr][0]
            r = rl + (rr - rl) * (ci - cl) / (cr - cl)
            # deviation of the curve from the chord: curvature over the gap, from the
            # neighbouring dashes
            nb = [path[k][0] for k in (cl - 40, cr + 40) if k in path]
            curv = abs((nb[0] + nb[1]) / 2 - (rl + rr) / 2) / 4 if len(nb) == 2 else 3.0
            extra = 3.0 + curv
            how = "in a gap between dashes (chord through the dash ends)"
        nb = [path[k][0] for k in (ci - 15, ci + 15) if k in path]
        slope = abs(nb[1] - nb[0]) / 30.0 if len(nb) == 2 else 0.0
        hw = extra + cal["misy"] + slope * cal["misx"]
        y = cal["ay"] * r + cal["by"]
        lo, hi = cal["ay"] * (r + hw) + cal["by"], cal["ay"] * (r - hw) + cal["by"]
        out.append({"x": float(x), "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
                    "px": [float(c), float(r)], "px_lo": float(r - hw), "px_hi": float(r + hw),
                    "note": "%s; %s; scale bar %.0f px, zero row %.1f" % (note, how, cal["bar"][2] - cal["bar"][1], cal["zero_row"])})
    return H.finish(fr, out)
