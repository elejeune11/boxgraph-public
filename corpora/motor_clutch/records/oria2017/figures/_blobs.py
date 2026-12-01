"""Marker reading for the scatter panels of Extended Data Fig. 4 (adhesion length in other cell types), where
open red circles (50 nm) carry their error-bar caps inside the ring and sit on top of the black disks
(100 nm) at low rigidity. Axes are calibrated by _kit.calibrate (see _kit.py); only the markers are read
differently.

- The series mask (colour from _kit.colour_mask) is taken in a window of +-1.5 r columns around the
  x position (r: the marker radius, the largest inscribed radius of the series mask with holes filled),
  and its holes are filled, so an open ring becomes a disk.
- The marker is the longest run of rows whose filled width is at least 1.6 r (its equator band, 1.2 r tall
  for a whole disk), at least 0.4 r tall; the centre is the middle of that band. The interval is half the
  difference between the band's height and 1.2 r (a cap or another marker lengthening or cutting it),
  plus 1 px and twice the y misfit.
- Error bars: from the centre the mask is followed up and down the centre column (+-3 px, gaps of 3 rows);
  an end more than 1.25 r from the centre (beyond the ring's stroke) is a bar, its end the middle of the last 0.3 r rows
  (the cap). An end within the marker is reported as at most the marker edge.
- A marker mostly hidden under another (no equator band): the centre is the middle of the visible part,
  with the marker radius as its interval, and the note says so.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location('oria2017_fig_kit', Path(__file__).with_name('_kit.py'))
_kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kit)


def read_markers(image, at, cfg):
    img = np.asarray(image)[..., :3]
    cal = _kit.calibrate(img, cfg)
    ys = cal["y"]
    bx0, by0, bx1, by1 = cal["box"]
    T = _kit.colour_mask(img, cfg["series"]["colour"])
    inside = np.zeros_like(T)
    inside[by0:by1, bx0:bx1] = True
    T &= inside
    lw = _kit.line_width(T)
    # the marker radius: the largest inscribed radius of the series mask with holes filled (bars and
    # caps are thinner than a marker)
    r = float(ndi.distance_transform_edt(ndi.binary_fill_holes(T)).max())
    out = []
    for x in [float(a) for a in at]:
        px = cal["x"].px(x)
        c0, c1 = int(max(bx0, px - 1.5 * r)), int(min(bx1, px + 1.5 * r))
        win = ndi.binary_fill_holes(T[:, c0:c1])
        width = win.sum(axis=1)
        band = _kit._runs(width >= 1.6 * r)
        band = [b for b in band if b[1] - b[0] + 1 >= 0.4 * r]
        notes = []
        if band:
            a, b = max(band, key=lambda ab: ab[1] - ab[0])
            cy = (a + b) / 2.0
            # the band of a whole disk is 1.2 r tall; a band cut or lengthened by a cap or another
            # marker moves its middle by at most half the difference
            pad = abs((b - a + 1) - 1.2 * r) / 2.0 + 1 + 2 * ys.misfit
            cols = np.nonzero(win[a:b + 1].any(axis=0))[0]
            cx = c0 + (cols.min() + cols.max()) / 2.0
            notes.append(f"marker r = {r:.1f} px, equator band rows {a}-{b}")
            hidden = False
        else:
            rows = np.nonzero(width > 0)[0]
            if len(rows) == 0:
                out.append({"x": x, "y": None, "note": "no marker of this series at this x"})
                continue
            # the visible part nearest the x column
            cy = float(np.median(np.nonzero(win)[0]))
            cx = px
            pad = r
            hidden = True
            notes.append(f"marker mostly hidden under another: centre of the visible part, +- r = {r:.1f} px")
        d = {"x": x, "y": ys.value(cy), "lo": ys.value(cy + pad), "hi": ys.value(cy - pad),
             "px": [float(cx), float(cy)]}
        if not hidden:
            e = 1.5 + 2 * ys.misfit
            ends = {}
            for direction in (-1, 1):
                cc = int(round(cx))
                rr, last, gap = int(round(cy)), int(round(cy)), 0
                while 0 < rr < T.shape[0] - 1:
                    if T[rr, cc - 3:cc + 4].any():
                        last, gap = rr, 0
                    else:
                        gap += 1
                        if gap > 3:
                            break
                    rr += direction
                if abs(last - cy) > 1.25 * r:
                    cap = last - direction * 0.15 * r
                    ends[direction] = cap
                else:
                    ends[direction] = None
            up, dn = ends[-1], ends[1]
            if up is None and dn is None:
                up, dn = cy - r, cy + r
                notes.append("error bar within the marker: at most the marker edge")
            elif up is None:
                up = cy - (dn - cy)
                notes.append("upper bar end within the marker: mirror of the lower")
            elif dn is None:
                dn = cy + (cy - up)
                notes.append("lower bar end within the marker: mirror of the upper")
            d.update({"bar_hi": ys.value(up), "bar_lo": ys.value(dn), "bar_hi_outer": ys.value(up - e - 0.15 * r),
                      "bar_lo_outer": ys.value(dn + e + 0.15 * r), "px_lo": float(up), "px_hi": float(dn)})
        d["note"] = "; ".join(notes)
        out.append(d)
    return out
