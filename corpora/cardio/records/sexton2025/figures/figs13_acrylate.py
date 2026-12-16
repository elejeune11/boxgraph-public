"""Fig. S13 (p. 63): 1H NMR spectrum of alginate methacrylate (the lowest, dark red trace): the chemical
shifts of the two acrylate peaks (Ha + Hb) inside the grey band. x of a reading is the peak's index
(1 = the upfield peak, 2 = the downfield one), y its chemical shift in ppm.

Calibration: the x axis is the longest dark horizontal row in the lower half of the crop (dark < 140).
Its ticks are the dark runs in the 32 px below it (the labels start lower); the long ones (at least 75 % of
the longest) are the half-ppm ticks. The axis has one more long, unlabelled tick at each end (where 9.0 and
-1.0 would be); when 21 are found these two are dropped, and the rest are matched from the left to 8.5,
8.0, ..., -0.5 (19 labels; the axis runs right to left); straight-line fit,
the misfit widens every interval.

The grey band: columns whose pixel 15 rows from the top of the crop is a neutral light grey (190-235,
channels within 8 of each other); the longest such run (vertical grid lines are a few px wide). Trace:
reddish ink (red minus blue at least 30; the black bracket and labels are neutral). In each band column the
trace's top row gives a height above the baseline (the median of those tops). Peaks: connected runs of
columns above half the highest height (separate runs over 15 px apart). Each peak's shift is the centre of
its half-height run; its interval spans every local apex within the run (the downfield-of-5.5 multiplet
has two) and the centre, widened by 2 px and the misfit.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

LABELS = [8.5 - 0.5 * k for k in range(19)]


def read(image, at):
    img = image[..., :3].astype(int)
    g = C.gray(image)
    H, W = g.shape
    dark = g < 140
    lo_half = H // 2
    rows = dark[lo_half:].sum(axis=1)
    xr = lo_half + int(np.argmax(rows))
    band_rows = [r for r in range(lo_half, H) if dark[r].sum() >= 0.9 * rows.max()]
    r_lo, r_hi = min(band_rows), max(band_rows)
    ticks = C.ticks_on_horizontal(image, r_lo, r_hi, "out", 32, 0, W, 140, 6)
    lens = []
    for c, a, b in ticks:
        col = int(round(c - 0.5))
        n = 0
        while r_hi + 1 + n < H and dark[r_hi + 1 + n, col]:
            n += 1
        lens.append(n)
    major = [t[0] for t, n in zip(ticks, lens) if n >= 0.75 * max(lens)]
    if len(major) == len(LABELS) + 2:  # the unlabelled long ticks at the two ends of the axis (9.0 and -1.0)
        major = major[1:-1]
    if len(major) != len(LABELS):
        raise RuntimeError(f"expected {len(LABELS)} labelled ticks, found {len(major)}: {list(zip([t[0] for t in ticks], lens))}")
    ax = C.Axis(major, LABELS)

    top = img[15]
    neutral = (np.ptp(top, axis=1) <= 8) & (top.mean(axis=1) > 190) & (top.mean(axis=1) < 235)
    c0, c1 = max(C.runs(neutral), key=lambda t: t[1] - t[0])
    red = (img[..., 0] - img[..., 2]) >= 30
    tops = {}
    for c in range(c0 + 3, c1 - 3):
        rr = np.flatnonzero(red[:r_lo, c])
        if len(rr):
            tops[c] = rr[0]
    base = float(np.median(list(tops.values())))
    cols = np.array(sorted(tops))
    h = np.array([base - tops[c] for c in cols], float)
    above = h >= 0.5 * h.max()
    peaks = []
    for s, e in C.runs(above):
        if peaks and cols[s] - peaks[-1][1] <= 15:
            peaks[-1] = (peaks[-1][0], cols[e - 1])
        else:
            peaks.append((cols[s], cols[e - 1]))
    out = []
    found = []
    for a, b in peaks:
        sel = (cols >= a) & (cols <= b)
        cc, hh = cols[sel], h[sel]
        flat = [int(cc[i]) for i in range(len(cc)) if hh[i] >= max(hh[max(i - 4, 0): i + 5])]
        apices = [m[0] - 0.5 for m in C.merge(flat, gap=4)]  # a flat top counts once, at its centre
        centre = (a + b + 1) / 2.0
        span = [min(apices + [centre]) - 2 - ax.misfit, max(apices + [centre]) + 2 + ax.misfit]
        found.append((ax.val(centre), centre, sorted(ax.val(p) for p in span), len(apices), b - a + 1))
    found.sort()
    for xv in at:
        k = int(float(xv))
        if k > len(found):
            out.append({"x": float(xv), "y": None, "note": f"only {len(found)} peaks above half height in the band"})
            continue
        y, pc, (lo, hi), napex, width = found[k - 1]
        out.append({"x": float(xv), "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(pc), float(base - 0.5 * h.max())],
                    "note": f"centre of the half-height run ({width} px wide, {napex} apex(es)); "
                            f"{len(found)} peaks found in the band; x misfit {ax.misfit:.2f} px"})
    return out
