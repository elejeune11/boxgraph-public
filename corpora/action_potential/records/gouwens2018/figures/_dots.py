"""Highlighted example cells in the scatter plots of Fig. 6 (page 9): the red dot (the pyramidal Nr5a1
cell of Fig. 6a, b, d, g) and the purple dot (the fast-spiking Pvalb cell of Fig. 6h). Each reading
returns one value per highlighted cell, indexed 1 (red) and 2 (purple), either the dot's horizontal
coordinate (the experiment's value) or its vertical coordinate (the model's value).

Calibration by the tick marks (_fi.calibrate_ticks: ticks below the x axis and left of the y axis,
matched in order to the printed labels, straight-line fit, largest misfit added). A dot is the
pixels of its colour (red r > 150, g, b < 90; purple r > 90, b > 90, g < 60) within 60 px of the
largest blob, at the centre of their bounding box (the dots are drawn over the other points, but the
grey identity line crosses some of them and may cut a dot in two). Interval +-3 px plus
the misfit."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("_fi", Path(__file__).with_name("_fi.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at, xlabels, ylabels, coord):
    cal = F.calibrate_ticks(image, xlabels, ylabels)
    rgb = image[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    masks = {1: (r > 150) & (g < 90) & (b < 90), 2: (r > 90) & (b > 90) & (g < 60)}
    out = []
    for a in at:
        k = int(float(a))
        m = masks[k].copy()
        m[:, : cal["yax"] + 5] = False
        lab, n = ndimage.label(m)
        if n == 0:
            out.append({"x": float(k), "y": None, "note": "dot not found"})
            continue
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        i = int(np.argmax(sizes)) + 1
        r0, c0 = ndimage.center_of_mass(m, lab, i)
        # the grey identity line is drawn over the dots and may cut a dot in two: take all pixels of
        # the colour within 60 px of the largest piece and use the centre of their bounding box
        ys, xs = np.nonzero(m)
        near = (np.abs(ys - r0) < 60) & (np.abs(xs - c0) < 60)
        rr = (ys[near].min() + ys[near].max()) / 2.0
        cc = (xs[near].min() + xs[near].max()) / 2.0
        if coord == "x":
            f, mis, p = cal["fx"], cal["xmis"], cc
        else:
            f, mis, p = cal["fy"], cal["ymis"], rr
        v = float(np.polyval(f, p))
        d = 3 * abs(f[0]) + mis
        out.append({"x": float(k), "y": v, "lo": v - d, "hi": v + d, "px": [float(cc), float(rr)],
                    "note": f"{'red' if k == 1 else 'purple'} dot, {int(sizes[i - 1])} px, {coord} coordinate; misfit {mis:.3g}"})
    return out
