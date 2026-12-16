"""Shared calibration and tracing for Fig. 11 (p. 14), rendered at 1200 dpi.

Fig. 11 has no frame. Its scales are drawn as rows of dots:
- current: above and below each trace a dotted line labelled +1 and -1 mA/cm2 on the right; record B
  also has a dotted line labelled 0. The drawing is slightly rotated (the dotted rows rise about 15 px
  from left to right), so each dotted line is a straight-line fit through its dots' centroids and
  is evaluated at the column being read; the largest dot scatter about its line is the misfit.
  Record B is calibrated by its +1, 0 and -1 lines (a three-point fit in each column). Record A has
  no 0 line: zero is taken midway between its +1 and -1 lines, and the distance from there to the
  trace's own level before the step (the short segment left of the step bar) is added to every
  interval of A, as the zero is uncertain by that much.
- time: the bottom row of dots, under the labels 0, 1, ... 12 msec. The dots are spaced half a label
  interval, so they are 0.5 ms marks; the long vertical bar through the figure, under the label 0,
  is t = 0. The time scale is the least-squares fit of dot column on 0.5 ms x index; its misfit
  (the dots are hand-placed) enters each interval through the trace's slope.

Dots are small round connected components (area 150-2500 px at this dpi); traces and the zero bar are
the large components.
"""
import numpy as np
from scipy import ndimage as ndi


def components(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    lab, n = ndi.label(dark)
    objs = ndi.find_objects(lab)
    sizes = ndi.sum(dark, lab, index=np.arange(1, n + 1))
    return dark, lab, objs, sizes


def dots(lab, objs, sizes):
    out = []
    for i, sl in enumerate(objs):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if 150 <= sizes[i] <= 2500 and max(h, w) <= 1.8 * min(h, w) and max(h, w) < 70:
            rr, cc = np.nonzero(lab[sl] == i + 1)
            out.append((float(cc.mean() + sl[1].start), float(rr.mean() + sl[0].start)))
    return out


def dot_rows(pts, tol=25):
    """Group dots into horizontal rows of at least 10 dots, top to bottom:
    [(median row, sorted columns, (slope, intercept, misfit))]."""
    pts = sorted(pts, key=lambda p: p[1])
    groups = []
    for c, r in pts:
        if groups and abs(r - np.median([q[1] for q in groups[-1]])) < tol:
            groups[-1].append((c, r))
        else:
            groups.append([(c, r)])
    out = []
    for g in groups:
        if len(g) < 10:
            continue
        c = np.array([q[0] for q in g])
        r = np.array([q[1] for q in g])
        s, i = np.polyfit(c, r, 1)
        mis = float(np.max(np.abs(np.polyval([s, i], c) - r)))
        out.append((float(np.median(r)), sorted(c.tolist()), (float(s), float(i), mis)))
    return out


def calibrate(image):
    dark, lab, objs, sizes = components(image)
    rows = dot_rows(dots(lab, objs, sizes))
    if len(rows) != 6:
        raise ValueError("expected 6 dotted rows (A: +1, -1; B: +1, 0, -1; time), found %d: %s"
                         % (len(rows), [round(r[0]) for r in rows]))
    lines = [r[2] for r in rows[:5]]                # A +1, A -1, B +1, B 0, B -1
    tcols = rows[5][1]
    bars = [i for i, sl in enumerate(objs)
            if (sl[0].stop - sl[0].start) > 300 and (sl[1].stop - sl[1].start) < 60]
    if not bars:
        raise ValueError("no vertical zero bar found")
    low = max(bars, key=lambda i: objs[i][0].stop)  # the piece of the bar that crosses the time row
    sl = objs[low]
    rr, cc = np.nonzero(lab[sl] == low + 1)
    c0 = float(np.median(cc[rr > rr.max() - 60]) + sl[1].start)
    tc = np.array([c for c in tcols if c > c0 + 20])
    sp = float(np.median(np.diff(tc)))
    idx = np.round((tc - c0) / sp)
    a, b = np.polyfit(idx * 0.5, tc, 1)            # column = a t + b
    tmis = float(np.max(np.abs(np.polyval([a, b], idx * 0.5) - tc)))
    return {"dark": dark, "lab": lab, "objs": objs, "sizes": sizes, "t": (a, b, tmis), "c0": c0,
            "lines": lines, "rows": [r[0] for r in rows]}


def line_row(line, col):
    return line[0] * col + line[1]


def scale(cal, rec, col):
    """(px per mA/cm2 [negative: up is positive current], row of zero, misfit px) at a column."""
    L = cal["lines"]
    if rec == "A":
        r1, rm1 = line_row(L[0], col), line_row(L[1], col)
        return (r1 - rm1) / 2.0, 0.5 * (r1 + rm1), max(L[0][2], L[1][2])
    y = np.array([1.0, 0.0, -1.0])
    p = np.array([line_row(L[2], col), line_row(L[3], col), line_row(L[4], col)])
    k, m = np.polyfit(y, p, 1)
    fitmis = float(np.max(np.abs(np.polyval([k, m], y) - p)))
    return float(k), float(m), fitmis + max(L[2][2], L[3][2], L[4][2])


def trace_label(cal, rec):
    """The trace of a record: the largest component wider than half the image lying between the
    record's +1 and -1 lines (A) or between B's +1 line and the time row (B)."""
    W = cal["dark"].shape[1]
    rws = cal["rows"]
    lo, hi = (rws[0], rws[1]) if rec == "A" else (rws[2], rws[5])
    best = None
    for i, sl in enumerate(cal["objs"]):
        w = sl[1].stop - sl[1].start
        mid = 0.5 * (sl[0].start + sl[0].stop)
        if w > 0.5 * W and lo < mid < hi and (best is None or cal["sizes"][i] > cal["sizes"][best]):
            best = i
    if best is None:
        raise ValueError("no trace for record %s" % rec)
    return best + 1


def runs(col):
    idx = np.nonzero(col)[0]
    if idx.size == 0:
        return []
    out, s = [], idx[0]
    for p, q in zip(idx[:-1], idx[1:]):
        if q - p > 1:
            out.append((s, p))
            s = q
    out.append((s, idx[-1]))
    return out


def centre(mask, col, near=None):
    rs = runs(mask[:, int(col)])
    if not rs:
        return None, None
    q = max(rs, key=lambda z: z[1] - z[0]) if near is None else min(rs, key=lambda z: abs(0.5 * (z[0] + z[1]) - near))
    return 0.5 * (q[0] + q[1]), q


def read_trace(image, at, rec):
    cal = calibrate(image)
    mask = cal["lab"] == trace_label(cal, rec)
    ta, tb, tmis = cal["t"]
    cols = np.nonzero(mask.any(axis=0))[0]
    left, right = int(cols.min()), int(cols.max())
    thick = [r[1] - r[0] + 1 for c in range(right - 300, right - 50, 10) for r in runs(mask[:, c])]
    width = float(np.median(thick))
    zero_extra, zero_note = 0.0, ""
    if rec == "A":
        # the trace's level before the step, against the midway zero
        pre = [centre(mask, c)[0] for c in range(left + 30, int(cal["c0"]) - 30, 10)]
        pre = [p for p in pre if p is not None]
        k0, m0, _ = scale(cal, "A", 0.5 * (left + cal["c0"]))
        zero_extra = abs(float(np.median(pre)) - m0)
        zero_note = (", plus %.1f px between the midway zero and the trace's level before the step"
                     " (%.3f mA/cm2)" % (zero_extra, zero_extra / abs(k0)))
    out = []
    for t in at:
        t = float(t)
        col = int(round(ta * t + tb))
        if col >= right - 5 or col <= cal["c0"] + 15:
            out.append({"x": t, "y": None, "note": "outside the trace (beyond its end or at the step bar)"})
            continue
        row, q = centre(mask, col)
        if row is None:
            out.append({"x": t, "y": None, "note": "no trace pixels in this column"})
            continue
        k, m, ymis = scale(cal, rec, col)
        rl, _ = centre(mask, col - 20, near=row)
        rr, _ = centre(mask, col + 20, near=row)
        dr = 0.0 if rl is None or rr is None else (rr - rl) / 40.0
        expected = width * float(np.sqrt(1 + dr ** 2))
        run_len = q[1] - q[0] + 1
        dpx = 3.0 + ymis + zero_extra
        note = ("trace %s; %d px vertical run (line %.0f px); interval: 3 px centring plus %.1f px "
                "dotted-line misfit" % (rec, run_len, width, ymis)) + zero_note
        if run_len > 1.4 * expected:
            dpx += 0.5 * (run_len - expected)
            note += ", widened by half the excess thickness (a calibration dot merges with the line here)"
        dt_px = 3.0 + tmis
        dpx += abs(dr) * dt_px
        note += ", plus slope x time uncertainty (%.1f px: 3 px plus %.1f px misfit of the 0.5 ms dots)" % (dt_px, tmis)
        y = (row - m) / k
        dy = dpx / abs(k)
        out.append({"x": t, "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(col), float(row)], "px_lo": float(row + dpx), "px_hi": float(row - dpx),
                    "note": note})
    return out
