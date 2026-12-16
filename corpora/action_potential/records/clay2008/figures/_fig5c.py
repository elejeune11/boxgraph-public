"""Fig. 5 (page 4, 1200 dpi), third pass: shared reading code for one trace of one panel.

panel 0 is (a) (V_step = -5 mV), 1 is (b) (V_step = -25 mV). cls: "black" (the dotted data), "magenta"
(the curve labelled HH, the HH 1952d prediction) or "blue" (the curve labelled revised HH).

The figure is a raster image embedded at about 200 dpi, so the 1200-dpi render shows 6-px blocks.
Colour classes, from the pixels themselves:
- magenta: r - g > 35, b - g > 15, g < 185 (the HH curve's core and its anti-aliased edge);
- blue: b - r > 30 and b > 35 (the revised curve; where the black dots lie on it the pixels stay bluish,
  so a run there is the two lines together and its interval covers both);
- black: max channel < 130 and b - r < 50 (dark pixels, including the dots lying on the blue curve).
Calibration, all from the image (as in the second pass, _fig5.py):
- panels are the two bands of rows with ink, split at the widest blank band;
- the L-shaped bar in panel (a): horizontal arm (left end to the centre of the vertical arm) is 3 ms,
  vertical arm (top to the centre row of the horizontal arm) is 0.4 mA cm^-2; panel (b) uses the same;
- the three lines of a panel start together on a flat foot. They are found as the widest connected
  component of all coloured and black ink (dilated 15 px so the dots join; labels stay apart). Zero
  current is the mean row of that component's ink in its first 40 columns; time zero is its left end
  (the record's start). The data trace is the black ink of that component. For a curve, at a column, the runs
of its colour within 3 columns; the one nearest the data's row there is taken (labels and leader lines
lie farther), and none farther than 250 px. A value is the run's centre; its interval is half
the run plus 3 px (half a 6-px raster block), plus 1% of the value for the scale bar.
"""
import numpy as np
from scipy import ndimage as ndi


def _masks(image):
    a = image[..., :3].astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    magenta = (r - g > 35) & (b - g > 15) & (g < 185)
    blue = (b - r > 30) & (b > 35) & ~magenta
    black = (a.max(axis=2) < 130) & (b - r < 50)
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


def _widest(mask):
    lab, n = ndi.label(ndi.binary_dilation(mask, iterations=15))
    best, bw = 0, -1
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        w = sl[1].stop - sl[1].start
        if w > bw:
            best, bw = i, w
    return (lab == best) & mask


def _runs(col):
    idx = np.nonzero(col)[0]
    out = []
    for i in idx:
        if out and i - out[-1][1] <= 4:
            out[-1][1] = int(i)
        else:
            out.append([int(i), int(i)])
    return out


def read_trace(image, at, panel, cls):
    masks = _masks(image)
    ink = masks["black"] | masks["magenta"] | masks["blue"]
    (a0, a1), (b0, b1) = _panels(ink)
    bar = _scale_bar(masks["black"][a0:a1])
    r0, r1 = (a0, a1) if panel == 0 else (b0, b1)
    curves = _widest(ink[r0:r1])
    data = curves & masks["black"][r0:r1]
    dcols = np.nonzero(curves.any(axis=0))[0]
    c0 = int(dcols[0])
    foot = np.nonzero(curves[:, c0:c0 + 40].any(axis=1))[0]
    y0 = float(foot.mean())
    tr = data if cls == "black" else masks[cls][r0:r1]
    res = []
    for t in at:
        c = int(round(c0 + t / bar["ms_per_px"]))
        drow = None
        for w in (3, 8, 15):
            d = _runs(data[:, max(0, c - w):c + w + 1].any(axis=1))
            if d:
                drow = float(np.mean([(p + q) / 2.0 for p, q in d]))
                break
        runs = _runs(tr[:, max(0, c - 3):c + 4].any(axis=1))
        if cls == "black" and not runs:
            runs = _runs(tr[:, max(0, c - 8):c + 9].any(axis=1))
        if not runs:
            res.append({"x": t, "y": None, "note": f"no {cls} ink at column {c}"})
            continue
        ref = drow if drow is not None else float(np.mean([(p + q) / 2.0 for p, q in runs]))
        p, q = min(runs, key=lambda pq: abs((pq[0] + pq[1]) / 2.0 - ref))
        if abs((p + q) / 2.0 - ref) > 250:
            res.append({"x": t, "y": None, "note": f"no {cls} ink within 250 px of the data at column {c}"})
            continue
        row = (p + q) / 2.0
        half = (q - p + 1) / 2.0 + 3.0
        y = (y0 - row) * bar["ma_per_px"]
        e = half * bar["ma_per_px"] + 0.01 * abs(y)
        res.append({"x": t, "y": y, "lo": y - e, "hi": y + e, "px": [float(c), float(r0 + row)],
                    "px_lo": float(r0 + row - half), "px_hi": float(r0 + row + half),
                    "note": f"run {q - p + 1} px; zero row {r0 + y0:.0f}, t = 0 at col {c0}; {bar['desc']}"})
    return res
