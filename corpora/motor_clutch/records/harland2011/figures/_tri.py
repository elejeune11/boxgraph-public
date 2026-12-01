"""Triangle symbols of Fig. 4 (bottom) of harland2011 read from their bases (second figure pass).

Axes are calibrated by `_gp.calibrate` (unchanged; see `_gp.py`). The symbols here overlap each
other (an upward and a downward triangle at the same point make a star) and the frame lines (the
symbols at x = 0.02 sit on the right frame line, one at the top-right corner), so they are not
template-matched. Instead each triangle is found from its horizontal base, which survives both:

  geometry  one clean downward triangle (the one at 0.0125 on the dashed line, the only one
            clear of every line), in a rectangle the stub gives in data coordinates, is
            measured from the image: its outer width w and height h, and the row of the small dot
            gnuplot draws at the data point (a component of at most 8 pixels inside the
            triangle). The dot's depth below the base's outer edge, as a fraction r of h, places
            the data point of every triangle of the panel (mirrored for upward ones).
  base      in the column of x, a base is a run of rows in which the dark run through that column
            has one end within 5 px of x +- w/2 (the triangle's base vertex) while spanning at
            least x - 0.45w to x + 0.45w. The plot lines (sloped) and the frame lines (which end
            at the frame corner, not at a vertex) do not qualify.
  side      an upward triangle has its sides above its base, h/2 up, near x +- w/4; a downward
            one below (in a star the probes of each base find only its own triangle). Of the
            bases of the series' kind inside the stub's y window, the stub's 'pick' says which
            is the series: the highest (the solid Cell Model line) or the lowest (the dashed
            Single SF line).

The value is the base edge -+ r h. Interval (95%): half the base's thickness, one pixel, the y
misfit, the dot's own size (2 px) and the spread of r over the clean triangles of the stub's
geometry boxes.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage


def _gp():
    sp = importlib.util.spec_from_file_location("harland2011_gp", Path(__file__).with_name("_gp.py"))
    gp = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(gp)
    return gp


def _geometry(gp, m, cal, box):
    xa, ya = cal["x"], cal["y"]
    x0, x1, y0, y1 = box
    c0, c1 = sorted((int(gp.to_px(xa, x0)), int(gp.to_px(xa, x1))))
    r0, r1 = sorted((int(gp.to_px(ya, y0)), int(gp.to_px(ya, y1))))
    sub = m[r0:r1, c0:c1]
    lab, k = ndimage.label(sub, structure=np.ones((3, 3)))
    sizes = ndimage.sum(sub, lab, range(1, k + 1))
    big = int(np.argmax(sizes)) + 1
    rr, cc = np.where(lab == big)
    top, bot = rr.min(), rr.max() + 1
    left, right = cc.min(), cc.max() + 1
    dots = [i + 1 for i, s in enumerate(sizes) if s <= 8]
    best = None
    for d in dots:
        dr, dc = ndimage.center_of_mass(lab == d)
        if top < dr < bot and left < dc < right:
            off = abs(dc + 0.5 - 0.5 * (left + right))
            if best is None or off < best[0]:
                best = (off, dr + 0.5)
    if best is None:
        raise ValueError("no dot inside the geometry triangle")
    h, w = float(bot - top), float(right - left)
    return {"h": h, "w": w, "r": (best[1] - top) / h}


def read_triangles(img, at, spec):
    gp = _gp()
    cal = gp.calibrate(img, spec)
    m = cal["mask"]
    xa, ya = cal["x"], cal["y"]
    geos = [_geometry(gp, m, cal, b) for b in spec["geometry"]]
    h = float(np.mean([g["h"] for g in geos]))
    w = float(np.mean([g["w"] for g in geos]))
    r = float(np.mean([g["r"] for g in geos]))
    r_spread = float(np.ptp([g["r"] for g in geos])) if len(geos) > 1 else 0.0
    up = spec["kind"] == "up"
    wy0, wy1 = spec["ywin"]
    rw0, rw1 = sorted((int(gp.to_px(ya, wy0)), int(gp.to_px(ya, wy1))))
    scale = spec.get("scale", 1.0)
    H, W = m.shape
    out = []
    for x in at:
        col = gp.xcol(cal, spec, x)
        c = int(np.floor(col))
        lo_c, hi_c = int(round(col - 0.45 * w)), int(round(col + 0.45 * w))
        vl, vr = col - 0.5 * w, col + 0.5 * w
        rows = []
        for row in range(max(rw0 - int(h), 0), min(rw1 + int(h), H)):
            if not m[row, c]:
                continue
            a = c
            while a - 1 >= 0 and m[row, a - 1]:
                a -= 1
            b = c
            while b + 1 < W and m[row, b + 1]:
                b += 1
            if a > lo_c or b < hi_c:
                continue
            if abs(a - vl) <= 5 or abs(b + 1 - vr) <= 5:
                rows.append(row)
        bases = gp._groups(rows)
        cands = []
        for g in bases:
            g0, g1 = int(g[0]), int(g[-1])
            probe = int(round(g0 - 0.5 * h)) if up else int(round(g1 + 0.5 * h))
            if not 0 <= probe < H:
                continue
            ok = 0
            for side in (-1, 1):
                cs = int(round(col + side * 0.25 * w))
                band = m[max(probe - 3, 0):probe + 4, max(cs - 6, 0):cs + 7]
                ok += bool(band.any())
            if ok == 2:
                edge = g1 + 1 if up else g0
                yv = edge - r * h if up else edge + r * h
                if rw0 <= yv <= rw1:
                    cands.append((yv, g0, g1))
        if not cands:
            out.append({"x": float(x), "y": None,
                        "note": f"no {'upward' if up else 'downward'} triangle base at this x in the window"})
            continue
        yv, g0, g1 = min(cands) if spec["pick"] == "highest" else max(cands)
        half = 0.5 * (g1 + 1 - g0) + 1.0 + ya["misfit"] + 1.0 + r_spread * h
        o = gp._value(cal, x, col, yv, half,
                      f"{'upward' if up else 'downward'} triangle from its base (rows {g0}-{g1}), "
                      f"w {w:.0f} px, h {h:.0f} px, dot at {r:.3f} h from the base edge "
                      f"({len(geos)} clean triangles, spread {r_spread:.3f}); {len(cands)} base(s) of this kind",
                      scale)
        out.append(o)
    return out
