"""Fig. 5P(vi) (p. 6): polar histogram of viability around the perfused channel (green curve), angle
clockwise from 0 deg at the top (labels 0, 30, ..., 330 deg around the plot), radius labelled 0, 20,
40, 60 along the 0 deg spoke. The panel is an embedded raster.

Calibration. Centre: the grey spokes (neutral grey: channel spread under 20, mean 120-225) through it; the
column with the longest grey vertical run and the row with the longest grey horizontal run. Radius: the
disk has a pale grey fill (about 205) and the rings are a little darker; along each ray (every 1 deg,
more than 4 deg from a spoke, and away from the labels along 0 deg) a neutral pixel more than 6 grey
levels below the running median (21 px) of the ray's profile is ring-dark, and the fraction of rays on
which a radius is ring-dark peaks at the rings (fraction over 0.35). The rings are equally spaced and
labelled 20, 40, 60 outwards: the first found is 20, and a ring at k times its radius (k up to 3, within
0.08) is 20 k; others (the unlabelled outer edge, at about 3.5) are dropped, and a ring the curve hides
may be missing. A line through the matched rings and r = 0 at the centre is fitted; its misfit (px)
widens every interval. Angle: the plot's
convention, 0 deg up and 90 deg to the right (the printed labels), so a ray at angle a points along
(sin a, -cos a) in image columns and rows.

Value: along the ray at each requested angle, the longest dark green run (green channel over red and
blue by 22, mean under 170) is the curve; the value is the radius of its centre; the interval adds its half-thickness, 0.5 px and the
misfit.
"""

import os
import sys

import numpy as np
from scipy.ndimage import median_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402


def _ray(mask, cx, cy, ang, rmax):
    t = np.arange(0, rmax, 0.5)
    a = np.deg2rad(ang)
    cols = np.round(cx + t * np.sin(a)).astype(int)
    rows = np.round(cy - t * np.cos(a)).astype(int)
    ok = (cols >= 0) & (cols < mask.shape[1]) & (rows >= 0) & (rows < mask.shape[0])
    v = np.zeros(len(t), bool)
    v[ok] = mask[rows[ok], cols[ok]]
    return t, v


def read(image, at):
    img = image[..., :3].astype(int)
    m = img.mean(axis=2)
    grey = (np.ptp(img, axis=2) < 20) & (m > 120) & (m < 225)
    H, W = grey.shape
    colrun = [max((e - s for s, e in C.runs(grey[:, c])), default=0) for c in range(W)]
    rowrun = [max((e - s for s, e in C.runs(grey[r])), default=0) for r in range(H)]
    cx_cols = [c for c in range(W) if colrun[c] >= 0.9 * max(colrun)]
    cy_rows = [r for r in range(H) if rowrun[r] >= 0.9 * max(rowrun)]
    cx = (min(cx_cols) + max(cx_cols) + 1) / 2.0
    cy = (min(cy_rows) + max(cy_rows) + 1) / 2.0
    rmax = min(cx, cy, W - cx, H - cy) - 2
    # rings: darker than the disk's pale grey fill (about 205); the fraction of angles (every 1 deg, away
    # from the spokes and from the labels along 0 deg) where a radius is ring-dark, peaks at the rings
    angs = [a for a in range(0, 360) if min(a % 30, 30 - a % 30) > 4 and not (a < 25 or a > 335)]
    ts = np.arange(30, rmax, 1.0)
    frac = np.zeros(len(ts))
    for a in angs:
        ar = np.deg2rad(a)
        cols = np.clip(np.round(cx + ts * np.sin(ar)).astype(int), 0, W - 1)
        rows = np.clip(np.round(cy - ts * np.cos(ar)).astype(int), 0, H - 1)
        prof = m[rows, cols]
        neutral = np.ptp(img[rows, cols], axis=1) < 20
        frac += ((median_filter(prof, size=21, mode="nearest") - prof) > 6) & neutral
    frac /= len(angs)
    found = [(ts[s] + ts[e - 1]) / 2.0 for s, e in C.runs(frac > 0.35)]
    if not found:
        raise RuntimeError("no rings found")
    s0 = found[0]
    pix, vals = [0.0], [0.0]
    for r in found:
        k = r / s0
        if round(k) <= 3 and abs(k - round(k)) < 0.08:
            pix.append(r)
            vals.append(20.0 * round(k))
    if len(pix) < 3:
        raise RuntimeError(f"too few labelled rings among {found}")
    rings = pix[1:]
    ax = C.Axis(pix, vals)
    # the curve: dark green (its core is about (50, 105, 70))
    green = ((img[..., 1] - np.maximum(img[..., 0], img[..., 2])) > 22) & (m < 170)
    out = []
    for xv in at:
        ang = float(xv)
        t, v = _ray(green, cx, cy, ang, rmax)
        rs = [(s, e) for s, e in C.runs(v) if e - s >= 2]
        if not rs:
            out.append({"x": ang, "y": None, "note": "no green pixels along this ray"})
            continue
        s, e = max(rs, key=lambda q: q[1] - q[0])
        rc = (t[s] + t[e - 1]) / 2.0
        half = (t[e - 1] - t[s]) / 2.0 + 0.5 + ax.misfit
        a = np.deg2rad(ang)
        out.append({"x": ang, "y": float(ax.val(rc)), "lo": float(ax.val(rc - half)), "hi": float(ax.val(rc + half)),
                    "px": [float(cx + rc * np.sin(a)), float(cy - rc * np.cos(a))],
                    "note": f"{len(rs)} green run(s) on the ray; rings at {', '.join(f'{r:.0f}' for r in rings[:3])} px; "
                            f"misfit {ax.misfit:.2f} px"})
    return out
