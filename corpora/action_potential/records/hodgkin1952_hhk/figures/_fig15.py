"""Shared calibration and tracing for Fig. 15 (p. 18), rendered at 1200 dpi.

Two columns of membrane current records (inward up), uncompensated feed-back: axon 17 at 6 degC
(left) and axon 18 at 22 degC (right), each with records labelled -50, -88, -100 and -113 mV at their
right ends, top to bottom.

- current: each column has its own bar 'I 1 mA/cm2' (a component 250-450 px tall and < 150 px wide
  in the upper part of the column); cap rows where it is widest within 40 px of each end.
- time: the 1 kc/s wave under the records. Its peaks are separate components; the left column's
  time base has narrow peaks (component width < 1.5 x the narrowest), the right column's broad ones
  (the right column was recorded at a faster sweep). Each column's ms per px is the least-squares
  slope of peak column on peak index (one period = 1 ms); the misfit is reported. The peak column
  is the mean column of the component's topmost 10 rows.
- zero and time origin of each record: the record's level before the step, from its baseline stub:
  a separate short horizontal dash ending within 200 px to the left of the record (or overlapping its
  start by up to 40 px), or
  else the record's own leftmost 30 columns (the stub drawn joined to it). t = 0 is the first column
  where the record leaves that level by more than 1.5 line widths (the start of the capacity notch
  at the step), so t is uncertain by a few px there.

Each record is its own connected component (checked: eight large components, four per column); it is
followed from its right end leftwards, taking in each column the run nearest the previous one.
"""
import numpy as np
from scipy import ndimage as ndi


def _runs(v):
    idx = np.nonzero(v)[0]
    if idx.size == 0:
        return []
    out, s = [], idx[0]
    for p, q in zip(idx[:-1], idx[1:]):
        if q - p > 1:
            out.append((s, p))
            s = q
    out.append((s, idx[-1]))
    return out


def calibrate(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    lab, n = ndi.label(dark)
    objs = ndi.find_objects(lab)
    sizes = ndi.sum(dark, lab, index=np.arange(1, n + 1))
    big = [i for i in range(n) if sizes[i] > 30000 and (objs[i][1].stop - objs[i][1].start) > 600]
    recs = {0: [], 1: []}
    for i in big:
        col = 0 if objs[i][1].start < 0.35 * W else 1   # left records end, right ones start, either side
        recs[col].append(i + 1)
    if len(recs[0]) != 4 or len(recs[1]) != 4:
        raise ValueError("expected 4 records per column, found %d and %d" % (len(recs[0]), len(recs[1])))
    bars = {}
    for i, sl in enumerate(objs):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 250 < h < 450 and w < 150 and sl[0].stop < 0.4 * H:
            m = lab[sl] == i + 1
            wid = m.sum(axis=1)
            cap = (sl[0].start + int(np.argmax(wid[:40])), sl[0].start + h - 40 + int(np.argmax(wid[-40:])))
            bars[0 if sl[1].start < 0.35 * W else 1] = cap
    if len(bars) != 2:
        raise ValueError("expected 2 scale bars, found %d" % len(bars))
    # timing wave peaks: components in the bottom 15%
    peaks = []
    for i, sl in enumerate(objs):
        if sl[0].start > 0.85 * H and sizes[i] > 8000:
            m = lab[sl] == i + 1
            rr, cc = np.nonzero(m)
            top = cc[rr < rr.min() + 10].mean() + sl[1].start
            peaks.append((float(top), sl[1].stop - sl[1].start))
    peaks.sort()
    wmin = min(p[1] for p in peaks)
    narrow = [p[0] for p in peaks if p[1] < 1.5 * wmin]
    broad = [p[0] for p in peaks if p[1] >= 1.5 * wmin]
    tb = {}
    for col, cols in ((0, narrow), (1, broad)):
        if len(cols) < 3:
            raise ValueError("too few timing peaks for column %d" % col)
        c = np.array(cols)
        k = np.arange(len(c), dtype=float)
        a, b = np.polyfit(k, c, 1)                  # px per ms = a
        tb[col] = (float(a), float(np.max(np.abs(np.polyval([a, b], k) - c))), len(c))
    return {"dark": dark, "lab": lab, "objs": objs, "recs": recs, "bars": bars, "tb": tb}


def record(cal, col, k):
    """Label of the k-th record from the top (by the row of its right end) in a column."""
    ends = []
    for L in cal["recs"][col]:
        sl = cal["objs"][L - 1]
        m = cal["lab"][sl] == L
        cc = m.shape[1] - 1
        rr = np.nonzero(m[:, cc])[0]
        ends.append((float(rr.mean() + sl[0].start), L))
    ends.sort()
    return ends[k][1]


def path(cal, L):
    sl = cal["objs"][L - 1]
    m = cal["lab"] == L
    out = {}
    prev = None
    for c in range(sl[1].stop - 1, sl[1].start - 1, -1):
        rs = _runs(m[:, c])
        if not rs:
            continue
        r = rs[0] if prev is None else min(rs, key=lambda z: abs(0.5 * (z[0] + z[1]) - prev))
        prev = 0.5 * (r[0] + r[1])
        out[c] = (prev, r[1] - r[0] + 1)
    return out


def read_record(image, at, col, k):
    cal = calibrate(image)
    L = record(cal, col, k)
    p = path(cal, L)
    cols = sorted(p)
    cmin = cols[0]
    widths = sorted(v[1] for v in p.values())
    width = float(widths[len(widths) // 4])
    # baseline: a separate dash ending within 200 px left of the record, or the record's own stub
    zero, how = None, ""
    p_start_row = p[cmin][0]
    for i, sl in enumerate(cal["objs"]):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h < 60 and 40 < w < 600 and -40 <= cmin - sl[1].stop < 200 and abs(0.5 * (sl[0].start + sl[0].stop) - p_start_row) < 300:
            rr, _ = np.nonzero(cal["lab"][sl] == i + 1)
            zero, how = float(rr.mean() + sl[0].start), "separate baseline dash"
            t0 = sl[1].stop
    if zero is None:
        stub = [p[c][0] for c in cols[:30]]
        zero, how = float(np.median(stub)), "the record's own stub (leftmost 30 columns)"
        t0 = next(c for c in cols if abs(p[c][0] - zero) > 1.5 * width)
    pxms, tmis, npk = cal["tb"][col]
    top, bot = cal["bars"][col]
    scale = 1.0 / (bot - top)
    out = []
    for t in at:
        t = float(t)
        c = int(round(t0 + pxms * t))
        if c not in p or c - 15 not in p or c + 15 not in p:
            out.append({"x": t, "y": None, "note": "outside the traced record"})
            continue
        row, thick = p[c]
        dr = (p[c + 15][0] - p[c - 15][0]) / 30.0
        expected = width * float(np.sqrt(1 + dr * dr))
        dpx = 3.0 + abs(dr) * (6.0 + tmis)
        note = ("zero from %s (row %.0f); t0 col %d; %.1f px per ms from %d wave peaks (misfit %.1f px); "
                "1 mA/cm2 = %d px; %d px run (line %.0f px); interval: 3 px + slope x (6 px origin + misfit)"
                % (how, zero, t0, pxms, npk, tmis, bot - top, thick, width))
        if thick > 1.4 * expected:
            dpx += 0.5 * (thick - expected)
            note += " + half the excess thickness"
        y = (zero - row) * scale
        dy = dpx * scale + abs(y) * (3.0 * np.sqrt(2) / (bot - top))
        note += " + bar-cap scale error"
        out.append({"x": t, "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(row)], "px_lo": float(row + dy / scale), "px_hi": float(row - dy / scale),
                    "note": note})
    return out
