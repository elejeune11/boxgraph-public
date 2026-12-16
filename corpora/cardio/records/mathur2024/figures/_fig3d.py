"""Shared reading code for Fig 3D of mathur2024 (PDF p. 9): violin plots of the pixel ratio
(AngioMT : in vivo) for constant (upper violin) and non-linear (lower violin) kinetics. Each violin
carries two dashed vertical lines and one solid vertical line; read as the 25th percentile, median
and 75th percentile (the dashed/solid/dashed convention of violin plots with quartiles; the printed
text beside each violin lists exactly these three statistics plus the mean, which is not drawn).

The panel is a raster embedded in the PDF. Only the printed tick labels 0, 1, 2, 3, 4 are typed in.

Calibration
  axes      dark ink (all channels < 110). The x axis is at the top: the first group of rows with dark
            ink over half the width. The y axis is the leftmost group of columns with dark ink over 30%
            of the height.
  x ticks   dark columns in a band 3-40 px above the axis line, grouped, matched left to right to
            0, 1, 2, 3, 4; straight-line fit, largest misfit reported.
  violins   the category ticks are the dark rows in a band 3-40 px left of the y axis: the first is the
            upper violin (constant kinetics), the second the lower (non-linear kinetics).
Lines
  in rows within 0.9 of the half spacing between the category ticks about the violin's tick, and in
  columns from ratio 0.4 to 1.8, the violin's interior in each column is the rows between the end of
  the first dark run (upper outline) and the start of the last (lower outline). The fraction of dark
  interior pixels is about 1 on the solid line, about 0.5 on a dashed line and 0 elsewhere. Columns
  with a fraction > 0.25 are grouped; groups with a mean fraction above 0.75 are solid. Each line's
  value is the centre of its group, +- (half its width + 1 px + the misfit + half the raster blur, the
  mean count of grey pixels flanking the y axis line in each row).
"""

import numpy as np


def _c():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("mathur2024_common", Path(__file__).with_name("_common.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_violin(img, which):
    c = _c()
    d = c.dark(img)
    H, W = d.shape
    xr = c.groups(np.flatnonzero(d.sum(1) > 0.5 * W))[0]
    yc = c.groups(np.flatnonzero(d.sum(0) > 0.3 * H))[0]
    band = d[max(xr[0] - 40, 0): xr[0] - 3, :]
    xt = c.centers(np.flatnonzero(band.any(axis=0)), gap=2)
    labels = [0, 1, 2, 3, 4]
    if len(xt) != len(labels):
        raise ValueError(f"x ticks: {xt}")
    a, b, mis = c.fit(xt, labels)
    # blur of the embedded raster: grey (neither ink nor paper) columns flanking the y axis line, averaged
    # over the rows of the plot; half of it is added to every interval (resampling can shift a line by it)
    gray = img[..., :3].astype(int).mean(axis=2)
    span = gray[xr[-1] + 20: H - 5, max(yc[0] - 12, 0): yc[-1] + 13]
    blur = float(((span > 60) & (span < 200)).sum(axis=1).mean()) / 2.0
    band = d[:, max(yc[0] - 40, 0): yc[0] - 3]
    cats = c.centers(np.flatnonzero(band[xr[-1] + 5:].any(axis=1)) + xr[-1] + 5, gap=2)
    if len(cats) != 2:
        raise ValueError(f"category ticks: {cats}")
    half = (cats[1] - cats[0]) / 2.0
    rc = cats[which]
    r0, r1 = int(max(rc - 0.9 * half, xr[-1] + 3)), int(min(rc + 0.9 * half, H))
    cmin, cmax = int((0.4 - a) / b), int((1.8 - a) / b)
    frac = np.zeros(W)
    for col in range(cmin, cmax + 1):
        rows = np.flatnonzero(d[r0:r1, col])
        runs = c.groups(rows, gap=1)
        if len(runs) == 1 and len(runs[0]) > 30:
            frac[col] = 1.0   # the solid line joins both outlines into one dark run
            continue
        if len(runs) < 2:
            continue
        i0, i1 = runs[0][-1] + 1, runs[-1][0]
        if i1 - i0 < 30:
            continue
        frac[col] = d[r0 + i0: r0 + i1, col].mean()
    lines = []
    for g in c.groups(np.flatnonzero(frac > 0.25), gap=2):
        lines.append({"col": float(np.mean(g)), "w": len(g), "f": float(frac[g].mean())})
    solid = [ln for ln in lines if ln["f"] > 0.75]
    dashed = [ln for ln in lines if ln["f"] <= 0.75]
    if len(solid) != 1 or len(dashed) != 2:
        raise ValueError(f"violin {which}: lines {lines}")
    order = [dashed[0], solid[0], dashed[1]] if dashed[0]["col"] < dashed[1]["col"] else [dashed[1], solid[0], dashed[0]]
    out = []
    for pct, ln in zip([25, 50, 75], order):
        e = ln["w"] / 2.0 + 1.0 + mis + blur
        v = a + b * ln["col"]
        out.append({"x": float(pct), "y": float(v), "lo": float(a + b * (ln["col"] - e)),
                    "hi": float(a + b * (ln["col"] + e)), "px": [ln["col"], float(rc)],
                    "note": f"{'solid' if ln['f'] > 0.75 else 'dashed'} line {ln['w']} px wide, dark fraction "
                            f"{ln['f']:.2f}; x misfit {mis:.1f} px; raster blur {blur:.1f} px"})
    return out
