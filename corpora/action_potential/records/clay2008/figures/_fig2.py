"""Fig. 2 (page 2, 1200 dpi): shared reading code for one of the three I_K records.

trace: 0 is the record labelled Vstep = 15 mV (the tallest), 1 is Vstep = -5 mV, 2 is Vstep = -25 mV.

Calibration, all from the image:
- the records are the three ink components (after joining the dots of each record) taller than 400 px;
  ordered by height, the tallest is labelled Io = 3.0, then 1.8, then 0.8 mA cm^-2 (labels matched by eye,
  as on the page);
- the figure has no current axis. Its zero is the flat start of each record (all three start at the
  holding potential, -75 mV, where I_K is taken as nil); its scale is the three horizontal bars that the
  caption says mark I_o, each a short dash to the right of its record's end: the bar rows against the
  printed I_o labels give a line through the common zero (least squares), whose misfit is reported and
  added to every interval;
- time is the 5 ms bar (the long thin horizontal segment at the bottom right), end to end;
- time zero is the left end of each record (where the record starts); the caption says the steps' initial
  times are offset from one another, so comparisons allow a bounded shift.
A value is the centre of the record's ink in the 7 columns around the time asked (widened to 21 columns
across a gap between dots); its interval is half that run plus 2 px, plus the scale misfit.
"""
import numpy as np
from scipy import ndimage as ndi

IO_LABELS = [3.0, 1.8, 0.8]  # the printed I_o labels, matched to the records from the top


def _calibrate(image):
    ink = image[..., :3].astype(int).max(axis=2) < 128
    lab, n = ndi.label(ndi.binary_dilation(ink, iterations=10))
    objs = ndi.find_objects(lab)
    traces = []
    for i, sl in enumerate(objs, start=1):
        h = sl[0].stop - sl[0].start
        if h > 400:
            traces.append((h, i, sl))
    traces.sort(key=lambda t: -t[0])
    if len(traces) != 3:
        raise ValueError(f"expected 3 records, found {[(t[0], t[2]) for t in traces]}")
    raw, rn = ndi.label(ink)
    rawobjs = ndi.find_objects(raw)
    recs = []
    for h, i, sl in traces:
        m = (lab == i) & ink
        cols = np.nonzero(m.any(axis=0))[0]
        c0, c1 = int(cols[0]), int(cols[-1])
        base = float(np.median(np.nonzero(m[:, c0:c0 + 60].any(axis=1))[0]))
        end_row = float(np.median(np.nonzero(m[:, c1 - 40:c1 + 1].any(axis=1))[0]))
        bar = None
        for j, s2 in enumerate(rawobjs, start=1):
            bh, bw = s2[0].stop - s2[0].start, s2[1].stop - s2[1].start
            if bh < 30 and 60 <= bw <= 300 and 20 < s2[1].start - c1 < 300:
                r = (s2[0].start + s2[0].stop - 1) / 2.0
                if abs(r - end_row) < 80 and (bar is None or abs(r - end_row) < abs(bar - end_row)):
                    bar = r
        if bar is None:
            raise ValueError("no I_o bar found")
        recs.append({"mask": m, "c0": c0, "c1": c1, "base": base, "bar": bar})
    zero = float(np.mean([r["base"] for r in recs]))
    spread = float(np.ptp([r["base"] for r in recs]))
    d = np.array([zero - r["bar"] for r in recs])
    io = np.array(IO_LABELS)
    k = float((d @ io) / (d @ d))  # mA/cm^2 per px, line through the zero
    misfit = float(np.max(np.abs(k * d - io)))
    # 5 ms bar: the widest thin horizontal component
    best = None
    for j, s2 in enumerate(rawobjs, start=1):
        bh, bw = s2[0].stop - s2[0].start, s2[1].stop - s2[1].start
        if bh < 30 and bw > 350 and (best is None or bw > best):
            best = bw
    ms_per_px = 5.0 / best
    desc = (f"zero row {zero:.0f} (start rows spread {spread:.0f} px); Io bars at rows "
            f"{[round(r['bar']) for r in recs]}: {k * 1000:.4f} mA/cm2 per 1000 px, misfit {misfit:.3f}; "
            f"5 ms = {best} px")
    return recs, zero, k, misfit, ms_per_px, desc


def read_trace(image, at, trace):
    recs, zero, k, misfit, ms_per_px, desc = _calibrate(image)
    r = recs[trace]
    m = r["mask"]
    res = []
    for t in at:
        c = int(round(r["c0"] + t / ms_per_px))
        rows = None
        for w in (3, 10):
            sel = np.nonzero(m[:, max(0, c - w):c + w + 1].any(axis=1))[0]
            if len(sel):
                rows = sel
                break
        if rows is None or c > r["c1"]:
            res.append({"x": t, "y": None, "note": f"no ink of the record at column {c}"})
            continue
        a, b = float(rows.min()), float(rows.max())
        row = (a + b) / 2.0
        half = (b - a + 1) / 2.0 + 2.0
        y = (zero - row) * k
        e = half * k + misfit * abs(y) / max(IO_LABELS) + 0.0
        res.append({"x": t, "y": y, "lo": y - e, "hi": y + e, "px": [float(c), row],
                    "px_lo": row - half, "px_hi": row + half,
                    "note": f"t = 0 at col {r['c0']}; {desc}"})
    return res
