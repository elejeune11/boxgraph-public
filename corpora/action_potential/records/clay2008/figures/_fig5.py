"""Fig. 5 (page 4, 1200 dpi): shared reading code for one trace of one panel of the I_K kinetics figure.

panel 0 is panel (a) (V_step = -5 mV), 1 is panel (b) (V_step = -25 mV). cls is the trace: "black"
(the dotted data), "magenta" (the HH prediction) or "blue" (the revised model's prediction), told
apart by colour.

Calibration, all from the image:
- Panels are the two bands of rows with ink, split at the widest blank band of rows.
- Time and current come from the L-shaped scale bar in panel (a) (the black component 300-800 px wide
  and 200-500 px tall whose arms run the full width and height of its box): its horizontal arm, from
  its left end to the centre of the vertical arm, is 3 ms; its vertical arm, from its top to the
  centre row of the horizontal arm, is 0.4 mA cm^-2. Panel (b) has no bar of its own and is read with
  the same scale.
- Zero current is the foot of the panel's black data trace (the mean centre row of its first 40
  traced columns): the figure has no zero line, and at the holding potential (-75 mV) I_K is taken as
  nil.
- Time zero is the left end of the panel's black data trace (where the record starts); comparisons
  allow a bounded shift for it.
The trace is found as the widest connected component of its colour class (dilated so the data's dots
join) and followed column by column from its right end (the plateau, where it is alone) leftwards,
keeping in each column the run of class pixels nearest the prediction from the previous columns, so
labels and leader lines are passed by. A value is the centre of that run, averaged over 5 columns;
its interval is half the run plus 2 px, and 1% of the value for the scale bar's read.
"""
import numpy as np
from scipy import ndimage as ndi


def _masks(image):
    a = image.astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(axis=2)
    black = (mx < 130) & (b - r < 50)
    magenta = (r > 130) & (r - g > 40) & (b - g > 25)
    blue = (b - r > 45) & (b > 90) & (r < 140) & ~magenta
    return {"black": black, "magenta": magenta, "blue": blue}


def _panels(ink):
    rows = np.nonzero(ink.any(axis=1))[0]
    k = int(np.argmax(np.diff(rows)))
    return (int(rows[0]), int(rows[k]) + 1), (int(rows[k + 1]), int(rows[-1]) + 1)


def _scale_bar(black):
    lab, n = ndi.label(black, structure=np.ones((3, 3)))
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if not (300 <= w <= 800 and 200 <= h <= 500):
            continue
        comp = lab[sl] == i
        rc = comp.sum(axis=1)
        cc = comp.sum(axis=0)
        if comp.mean() >= 0.15 or rc.max() < 0.8 * w or cc.max() < 0.8 * h:
            continue
        hr = sl[0].start + np.nonzero(rc > 0.6 * rc.max())[0].mean()
        vc = sl[1].start + np.nonzero(cc > 0.6 * cc.max())[0].mean()
        top = sl[0].start + np.nonzero(comp.any(axis=1))[0].min()
        left = sl[1].start + np.nonzero(comp.any(axis=0))[0].min()
        return {"ms_per_px": 3.0 / (vc - left), "ma_per_px": 0.4 / (hr - top),
                "desc": f"bar: 3 ms = cols {left}-{vc:.1f}, 0.4 mA/cm2 = rows {top}-{hr:.1f}"}
    raise ValueError("no L-shaped scale bar found")


def _runs(rows):
    if len(rows) == 0:
        return []
    out, s = [], rows[0]
    for i in range(1, len(rows)):
        if rows[i] - rows[i - 1] > 3:
            out.append((s, rows[i - 1]))
            s = rows[i]
    out.append((s, rows[-1]))
    return out


def _trace(mask):
    """Follow the widest component of `mask` from its right end leftwards: {col: (centre row, run length)}."""
    lab, n = ndi.label(ndi.binary_dilation(mask, iterations=8))
    best, bw = None, -1
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        w = sl[1].stop - sl[1].start
        if w > bw:
            best, bw = (i, sl), w
    i, sl = best
    comp = (lab == i) & mask
    c_seed = sl[1].stop - 1
    while not comp[:, c_seed].any():
        c_seed -= 1
    seed = float(np.median(np.nonzero(comp[:, max(0, c_seed - 20):c_seed + 1].any(axis=1))[0]))
    got = {}
    W = mask.shape[1]
    for step in (-1, 1):  # leftwards from the seed, then rightwards
        c, pred, slope, miss, hist = c_seed, seed, 0.0, 0, []
        while 0 <= c < W and miss < 400:
            runs = _runs(np.nonzero(mask[:, max(0, c - 2):c + 3].any(axis=1))[0])
            cand = [((a + b) / 2.0, b - a + 1) for a, b in runs]
            cand = [x for x in cand if abs(x[0] - pred) < 25]
            if cand:
                ctr, ln = min(cand, key=lambda x: abs(x[0] - pred))
                got[c] = (ctr, ln)
                hist.append((c, ctr))
                miss = 0
                if len(hist) >= 10:
                    h = np.array(hist[-10:], float)
                    slope = float(np.polyfit(h[:, 0], h[:, 1], 1)[0])
                pred = ctr + step * slope
            else:
                miss += 1
                pred += step * slope
            c += step
    return got


def read_trace(image, at, panel, cls):
    masks = _masks(image)
    ink = masks["black"] | masks["magenta"] | masks["blue"]
    (a0, a1), (b0, b1) = _panels(ink)
    bar = _scale_bar(masks["black"][a0:a1])
    r0, r1 = (a0, a1) if panel == 0 else (b0, b1)
    data = _trace(masks["black"][r0:r1])
    tr = data if cls == "black" else _trace(masks[cls][r0:r1])
    dcols = sorted(data)
    c0 = dcols[0]
    y0 = float(np.mean([data[c][0] for c in dcols[:40]]))
    res = []
    for t in at:
        c = int(round(c0 + t / bar["ms_per_px"]))
        pts = [tr[k] for k in range(c - 2, c + 3) if k in tr]
        if not pts:
            res.append({"x": t, "y": None, "note": f"no {cls} pixels on the traced line at column {c} "
                                                   "(hidden under another trace)"})
            continue
        row = float(np.mean([p[0] for p in pts]))
        run = float(np.mean([p[1] for p in pts]))
        half = run / 2.0 + 2.0
        y = (y0 - row) * bar["ma_per_px"]
        e = half * bar["ma_per_px"] + 0.01 * abs(y)
        res.append({"x": t, "y": y, "lo": y - e, "hi": y + e, "px": [float(c), float(r0 + row)],
                    "px_lo": float(r0 + row - half), "px_hi": float(r0 + row + half),
                    "note": f"run {run:.0f} px; zero row {r0 + y0:.0f}, t = 0 at col {c0}; {bar['desc']}"})
    return res
