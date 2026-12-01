"""Fig. S1 (PDF p. 16): relative fluorescence of the fibronectin conjugated to the gradient gel, the
black open circles joined by a dashed line, with their black error bars (right axis, RFU).

Everything is found in the image:
- x axis: the bottom axis line and its tick marks, matched to the printed labels 150 ... 1200
  (x_axis in _kit.py).
- right y axis: the longest dark vertical line in the right part of the crop (the frame's right
  side) and its tick marks, matched to the printed labels 1, 0.8, ..., 0 (y_axis in _kit.py,
  searched from 80% of the width).
- each point: at the column of the requested x, the error-bar stem is the column (within
  +-40 px) with the longest run of black (not red) ink; the caps are the rows at both ends of the
  stem where the ink is wider than the stem. The open circle is found by matching a ring
  template (radius fitted between 20 and 50 px) along the stem: the row where the most ring pixels
  are black. The thick fit line and the dashed line cross some rings; the ring score is taken
  over the whole circumference, so a crossing raises all rows near it alike.
- interval: 5 px (ring fit, and its offset from the error bar's centre) plus the axis misfit; error-bar ends widened by half the cap
  thickness + 1 px and the misfit."""
import importlib.util
from pathlib import Path

import numpy as np


def _kit():
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


XLABELS = ["150", "300", "450", "600", "750", "900", "1050", "1200"]
YLABELS = ["1", "0.8", "0.6", "0.4", "0.2", "0"]


def _ring_score(d, cr, cc, r):
    t = np.linspace(0, 2 * np.pi, 180, endpoint=False)
    rr = np.round(cr + r * np.sin(t)).astype(int)
    cc_ = np.round(cc + r * np.cos(t)).astype(int)
    ok = (rr >= 0) & (rr < d.shape[0]) & (cc_ >= 0) & (cc_ < d.shape[1])
    # a ring pixel counts if black ink lies within 2 px of it (anti-aliased thin outline)
    hit = 0
    for a, b in zip(rr[ok], cc_[ok]):
        if d[max(0, a - 2):a + 3, max(0, b - 2):b + 3].any():
            hit += 1
    return hit / ok.sum()


def read(image, at):
    k = _kit()
    xa = k.x_axis(image, XLABELS)
    W = image.shape[1]
    ya = k.y_axis(image, YLABELS, x_from=int(0.8 * W), frac=1.0)
    d = k.dark_mask(image, 110)
    d[:, int(ya.col0) - 3:] = False          # the right frame and its labels
    d[int(xa.row0) - 3:] = False             # the bottom axis
    out = []
    for xv in at:
        col = int(round((xv - xa.b) / xa.a))
        best = None
        for c in range(col - 40, col + 41):
            rr = k.runs(d[:, c], gap=3)
            if rr:
                L = max(rr, key=lambda t: t[1] - t[0])
                if best is None or L[1] - L[0] > best[1][1] - best[1][0]:
                    best = (c, L)
        if best is None or best[1][1] - best[1][0] < 60:
            out.append({"x": xv, "y": None, "note": "no black error-bar stem found at this x"})
            continue
        sc, (s0, s1) = best
        stem_cols = [c for c in range(sc - 8, sc + 9) if d[(s0 + s1) // 2 - 3:(s0 + s1) // 2 + 3, c].all()]
        sw = max(1, len(stem_cols))

        def cap(rows):
            cr = [r for r in rows if d[r, sc - 40:sc + 41].sum() > 3 * sw]
            return (min(cr), max(cr)) if cr else None
        ct = cap(range(s0, min(s1, s0 + 25)))
        cb = cap(range(max(s0, s1 - 25), s1))
        # ring template along the stem
        cands = []
        for r in range(20, 51, 2):
            for row in range(s0 + 10, s1 - 10, 2):
                cands.append((_ring_score(d, row, sc, r), r, row))
        sc0, rad, row0 = max(cands)
        fine = [(_ring_score(d, row, sc, rr), rr, row) for rr in range(rad - 2, rad + 3)
                for row in range(row0 - 4, row0 + 5)]
        score, rad, crow = max(fine)
        y = ya(crow)
        # the ring score is flat over a few rows (2 px tolerance); the circle and bar centres differ
        # by up to ~4 px: 5 px covers both
        unc = 5 * ya.per_px + ya.misfit_val
        rec = {"x": xv, "y": y, "lo": y - unc, "hi": y + unc, "px": [sc, crow]}
        note = (f"stem column {sc}, rows {s0}-{s1}; ring radius {rad} px at row {crow} "
                f"(score {score:.2f}); axis misfit {ya.misfit_val:.4f}")
        if ct and cb:
            rt, rb = (ct[0] + ct[1]) / 2, (cb[0] + cb[1]) / 2
            hi_, lo_ = ya(rt), ya(rb)
            w = (max(ct[1] - ct[0], cb[1] - cb[0]) / 2 + 1) * ya.per_px + ya.misfit_val
            rec.update(bar_lo=lo_, bar_hi=hi_, bar_lo_outer=lo_ - w, bar_hi_outer=hi_ + w,
                       px_lo=rt, px_hi=rb)
            note += f"; caps at rows {rt:.1f} and {rb:.1f} (bar centre {ya((rt + rb) / 2):.3f})"
        else:
            note += "; caps not found"
        rec["note"] = note
        out.append(rec)
    return out
