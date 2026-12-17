"""Fig. 3 D right (PDF p. 6): vector strength against input frequency, the navy markers with
error bars (sine + noise injection, n = 14, adapted from ref. 23). Calibration in _fig3d.py.

Markers. Navy: blue at least 50 above red, blue over 80, red under 110. A marker is found as a
group of navy pixels more than 25 px from any non-navy pixel (the joining line is about 27 px
thick, so its inside is never 25 px from its edge; the markers are about 85 px wide). Its column
is the group's centroid.

Vertical extent. From the group's centroid row, the navy run along the marker's column (any
navy within 12 px of it: the stem may sit up to a block and a half off the group's centroid) is followed up and down to its ends (`up`, `dn`): the outer edges of the
caps, or of the marker where the bar is hidden in it.

Caps. A cap stands clear of the marker when, going from the centre row to the end, the navy
run along the row (through the marker's column or through the stem's column, the median navy
column one block inside the upper end) first narrows below 0.6 of the marker's width (the
group's width plus the 25 px margin on each side): the stem between marker and cap, and then
widens again: the cap. A clear cap's line is about 2 blocks thick, so the bar end is the outer edge
less 8 px, read to +/- 8 px plus the calibration misfit (outer interval). Without a visible cap
the bar is hidden in the marker and is reported as at most the marker's edge.

Centre row. The midpoint of `up` and `dn` (symmetric bars: their geometric midpoint on the log
axis differs from the arithmetic one by under 3 px here) and the centroid of the group (biased
by where the joining line meets the marker) are both candidates: the value is the midpoint and
its interval spans both, widened by a block and the calibration misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location("brette_fig3d", Path(__file__).with_name("_fig3d.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def _hrun(mask, row, col):
    """Width of the run of the mask through (row, col) along the row."""
    if not mask[row, col]:
        return 0
    a = col
    while a - 1 >= 0 and mask[row, a - 1]:
        a -= 1
    b = col
    while b + 1 < mask.shape[1] and mask[row, b + 1]:
        b += 1
    return b - a + 1


def read(image, at):
    cal = F.calibrate(image)
    rgb = cal["rgb"]
    r, b = rgb[..., 0], rgb[..., 2]
    navy = (b - r > 50) & (b > 80) & (r < 110)
    inside = np.zeros_like(navy)
    inside[cal["top"] + 8:cal["bottom"] - 8, cal["left"] + 8:cal["right"] - 8] = True
    navy &= inside
    edt = ndi.distance_transform_edt(navy)
    lab, n = ndi.label(edt > 25)
    BLOCK = F.BLOCK
    err = BLOCK + cal["mis"]
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab[sl] == i)
        crow = float(rr.mean() + sl[0].start)
        col = float(cc.mean() + sl[1].start)
        ic = int(round(col))
        band = navy[:, ic - 12:ic + 13].any(axis=1)
        k = int(round(crow))
        up = k
        while up - 1 >= 0 and band[up - 1]:
            up -= 1
        dn = k
        while dn + 1 < len(band) and band[dn + 1]:
            dn += 1
        row = (up + dn) / 2.0
        # the marker's width: its group's width plus the 25 px margin on each side (the run
        # through the centre row would include the joining line)
        w_mid = (sl[1].stop - sl[1].start) + 50
        stem_col = int(round(np.median(np.flatnonzero(navy[up + int(BLOCK), ic - 60:ic + 61])))) + ic - 60

        def neck(rows):
            """A row narrower than 0.6 of the marker, followed (outward) by a wider one."""
            ws = [max(_hrun(navy, q, c) for c in (ic, stem_col)) for q in rows]
            narrow = [j for j, w in enumerate(ws) if w < 0.6 * w_mid]
            return bool(narrow) and any(w >= 0.6 * w_mid for w in ws[narrow[0]:])

        w_top = w_mid * 2 if neck(range(int(row), up - 1, -1)) else 0
        w_bot = w_mid * 2 if neck(range(int(row), dn + 1)) else 0
        lo_px = min(row, crow) - err
        hi_px = max(row, crow) + err
        res = {"x": F.x_of(cal, col), "y": F.y_of(cal, row),
               "lo": F.y_of(cal, hi_px), "hi": F.y_of(cal, lo_px),
               "px": [col, row], "px_lo": lo_px, "px_hi": hi_px}
        notes = [f"marker at column {col:.0f}; navy extent rows {up}-{dn}, group centroid row {crow:.0f}; "
                 f"x read to [{F.x_of(cal, col - err):.3g}, {F.x_of(cal, col + err):.3g}] Hz"]
        caps = []
        for name, edge, w, sgn in (("upper", up, w_top, 1), ("lower", dn, w_bot, -1)):
            if w > 1.15 * w_mid:
                end = edge + sgn * BLOCK
                caps.append((name, end, end - sgn * err, end + sgn * err))
            else:
                caps.append((name, edge, edge - sgn * cal["mis"], edge + sgn * (BLOCK + cal["mis"])))
                notes.append(f"{name} bar end hidden in the marker: reported as at most the marker edge")
        (_, e_up, o_up, _), (_, e_dn, o_dn, _) = caps
        res["bar_hi"] = F.y_of(cal, e_up)
        res["bar_lo"] = F.y_of(cal, e_dn)
        res["bar_hi_outer"] = F.y_of(cal, o_up)
        res["bar_lo_outer"] = F.y_of(cal, o_dn)
        res["note"] = "; ".join(notes)
        out.append(res)
    out.sort(key=lambda d: d["x"])
    return out
