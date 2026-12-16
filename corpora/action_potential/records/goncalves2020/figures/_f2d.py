"""Fig. 2d (page 6): relative error of posterior estimation against the number of simulations, for one
method (one line colour), with its shaded 95% CI band.

Calibration (see _ax.py): y from the three tick marks left of the y spine, matched to the printed
labels 0.0, 0.5, 1.0; x (log10) from the three longest tick marks below the x spine (the decades),
matched to 10^4, 10^5, 10^6, the shorter minor ticks being left out.
Reading: in the column of each requested x (moved 4 px inwards at the two ends of the line, where the
line and band end), the line is the run of pixels of the method's colour nearest the previous reading
(start: the run's median row over the whole plot); its centre is the value. The interval is a quarter
of the line's thickness + 2 px + the calibration misfit. The CI band is the run of tinted (non-paper)
pixels that contains the line; its two ends are the error-bar ends, widened by 3 px for the
anti-aliased edge.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def read_method(image, at, rgb):
    d = A.dark(image, 60)
    H, W = d.shape
    yc0, yc1, yr0, yr1 = A.y_spine(d, 0, W // 3)
    xr0, xr1, xc0, xc1 = A.x_spine(d, H // 2, H)
    yt = A.y_ticks(d, yc0, yr0, yr1)
    fy, iy, my = A.fit(sorted(yt), [1.0, 0.5, 0.0])
    xt = A.x_ticks(d, xr1, xc0, xc1)
    longest = max(n for _, n in xt)
    major = sorted(c for c, n in xt if n >= 0.75 * longest)
    fx, ix, mx = A.fit(major, [1e4, 1e5, 1e6], log=True)
    m = A.colour(image, rgb, 50)
    m[:, : yc1 + 5] = False
    m[xr0 - 5:, :] = False
    # the curve: connected patches of its colour that span at least 1000 columns or 100 rows (a line
    # crossing on top may cut it in two); the legend's sample line (short and flat) and specks are not
    lab, n = ndimage.label(m)
    keep = np.zeros(n + 1, bool)
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl[1].stop - sl[1].start >= 1000 or sl[0].stop - sl[0].start >= 100:
            keep[k] = True
    m = keep[lab]
    cols = np.nonzero(m.any(axis=0))[0]
    first, last = int(cols.min()), int(cols.max())
    paper = image[..., :3].astype(int).min(axis=2) < 246
    out = []
    for xs in at:
        x = float(xs)
        c = int(round(float(ix(x))))
        note = ""
        if c < first + 4:
            c, note = first + 4, "read 4 px inside the line's left end; "
        if c > last - 4:
            c, note = last - 4, "read 4 px inside the line's right end; "
        rr = A.runs(m[:, c])
        if not rr:
            out.append({"x": x, "y": None, "note": "line not found in this column"})
            continue
        # the line: the longest run of its colour in the column
        a, b = max(rr, key=lambda t: t[1] - t[0])
        row = (a + b) / 2.0
        th = b - a + 1
        y = float(fy(row))
        per = abs(float(fy(0.0)) - float(fy(1.0)))
        dy = (th / 4.0 + 2 + my) * per
        # the band: the non-paper run containing the line
        ba, bb = a, b
        while ba > 0 and paper[ba - 1, c]:
            ba -= 1
        while bb < H - 1 and paper[bb + 1, c]:
            bb += 1
        hi, lo = float(fy(ba)), float(fy(bb))
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c, row],
                    "bar_lo": lo, "bar_hi": hi,
                    "bar_lo_outer": lo - (3 + my) * per, "bar_hi_outer": hi + (3 + my) * per,
                    "px_lo": ba, "px_hi": bb,
                    "note": note + f"line {th} px thick; y misfit {my:.2f} px, x misfit {mx:.2f} px"})
    return out
