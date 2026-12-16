"""Shared reading code for Fig 1G of mathur2024 (PDF p. 4): violin plots of the element quality of the
meshes of three representative images (Image # 1, 2, 3 from the top). Each violin is a coloured line
from its smallest value to the right, widening near 1, with a thick black dashed vertical line (the
median, in the Prism convention also used for the thin dotted quartile lines beside it). The panel is a
raster embedded in the PDF. Only the printed tick labels 0.0, 0.5, 1.0 are typed in.

Calibration
  axes      dark ink (all channels < 110). The x axis is the lowest group of rows with dark ink over 30%
            of the width; the y axis the leftmost group of columns with dark ink over 30% of the height.
  x ticks   dark columns in a band 3-40 px below the axis line, right of the y axis, grouped; there are
            five, the 1st, 3rd and 5th labelled 0.0, 0.5, 1.0 (the others unlabelled halfway marks, not
            used); straight-line fit through the three, largest misfit reported.
  violins   the category ticks: dark rows in a band 3-40 px left of the y axis, top to bottom images 1-3.
Values (x = 0: the smallest value, the violin's left end; x = 50: the median line)
  left end  coloured ink (channel spread > 80, not dark) in the rows within 3 px of the violin's tick:
            its leftmost column. The violin is read as drawn to the data minimum (Prism truncates
            violins at the data range by default; the paper does not say), +- (the width of the
            column band where the ink fades from paper to full colour + 2 px + misfit).
  median    dark ink in the rows within 0.25 of the tick spacing about the violin's tick (the 'Mean ='
            text lies further up), right of x = 0.8: the column group with the most dark pixels; its
            centre +- (half its width + 2 px + misfit + the fade width).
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
    xr = c.groups(np.flatnonzero(d.sum(1) > 0.3 * W))[-1]
    yc = c.groups(np.flatnonzero(d.sum(0) > 0.3 * H))[0]
    x0 = yc[0]
    band = d[xr[-1] + 3: xr[-1] + 40, x0:]
    xt = [x0 + v for v in c.centers(np.flatnonzero(band.any(axis=0)), gap=2)]
    if len(xt) != 5:
        raise ValueError(f"x ticks: {xt}")
    a, b, mis = c.fit([xt[0], xt[2], xt[4]], [0.0, 0.5, 1.0])
    band = d[: xr[0] - 3, max(yc[0] - 40, 0): yc[0] - 3]
    cats = c.centers(np.flatnonzero(band.any(axis=1)), gap=2)
    if len(cats) != 3:
        raise ValueError(f"category ticks: {cats}")
    rc = cats[which]
    half = (cats[1] - cats[0]) / 2.0
    rgb = img[..., :3].astype(int)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    colour = (sat > 80) & ~d
    rows = slice(int(rc - 3), int(rc + 4))
    cols = np.flatnonzero(colour[rows, yc[-1] + 3:].any(axis=0)) + yc[-1] + 3
    if len(cols) == 0:
        raise ValueError("no violin ink")
    left = int(cols[0])
    faint = np.flatnonzero((sat[rows, yc[-1] + 3: left + 1] > 20).any(axis=0)) + yc[-1] + 3
    fade = float(left - faint[0]) if len(faint) else 0.0
    out = []
    e = fade + 2.0 + mis
    out.append({"x": 0.0, "y": float(a + b * left), "lo": float(a + b * (left - e)), "hi": float(a + b * (left + e)),
                "px": [float(left), float(rc)],
                "note": f"left end of the violin; fade {fade:.0f} px; x misfit {mis:.1f} px"})
    r0, r1 = int(rc - 0.5 * half), int(rc + 0.5 * half)
    c0 = int((0.8 - a) / b)
    prof = d[r0:r1, c0:].sum(axis=0)
    gs = c.groups(np.flatnonzero(prof > 0.2 * (r1 - r0)), gap=1)
    if not gs:
        raise ValueError("no median line")
    g = max(gs, key=lambda g: prof[np.array(g)].sum())
    col = c0 + float(np.mean(g))
    e = len(g) / 2.0 + 2.0 + mis + fade
    out.append({"x": 50.0, "y": float(a + b * col), "lo": float(a + b * (col - e)), "hi": float(a + b * (col + e)),
                "px": [col, float(rc)],
                "note": f"black dashed median line, {len(g)} px wide; x misfit {mis:.1f} px; fade {fade:.0f} px"})
    return out
