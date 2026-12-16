"""Grouped bar charts of normalized HH voltage features (Fig. 4c right, page 10; Appendix 1-figure 10d,
page 42): for each feature (sp, rpot, sigma_rpot, m1, m2, m3, m4: x = 1..7, the tick marks below the
x spine from the left) three bars, one per colour; this reads the bars of one colour.

Calibration (see _ax.py): y from the three tick marks left of the y spine matched, top to bottom, to
the printed labels 1, -2, -5; x categories from the seven tick marks below the x spine.
Reading:
- a bar is a run of columns holding at least 3 pixels of the colour (at least 0.6 times as wide as
  the widest such run), assigned to the nearest tick; its centre column is read.
  Its value is the end of the bar farthest from the zero row (top for a positive bar, bottom for a
  negative one), +-3 px + misfit;
- a bar too small to have its colour (the sigma_rpot group, drawn as hairlines) is found as the
  non-paper ink near the zero row at the column where this colour's bars sit in the other groups (their
  median offset from the tick); its value is the centre of that ink, and the interval spans it; where
  there is no ink at all there (the observation's sigma_rpot bar) the position is left out;
- the SD error bar is unsaturated (grey to black) ink in the bar's centre columns beyond
  the bar end (a thin cap, up to 15 px of paper away from the bar end); its farthest row is the upper (or lower) SD end, and the other end, hidden inside the
  bar, is taken as the mirror of it about the bar end. Ends widened by 3 px. If no grey shows beyond
  the bar end the error bar is reported as hidden (at most 3 px).
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

COLOURS = {"green": (52, 196, 92), "purple": (140, 100, 188), "magenta": (212, 52, 140),
           "orange": (248, 128, 56)}


def read_colour(image, at, name, labels=(1.0, -2.0, -5.0), rgb=None):
    rgb = COLOURS[name] if rgb is None else rgb
    d = A.dark(image, 40)
    H, W = d.shape
    yc0, yc1, yr0, yr1 = A.y_spine(d, 0, W // 3)
    xr0, xr1, xc0, xc1 = A.x_spine(d, H // 2, H)
    yt = sorted(A.y_ticks(d, yc0, yr0, yr1))
    fy, iy, my = A.fit(yt, list(labels))
    per = abs(float(fy(0.0)) - float(fy(1.0)))
    xt = sorted(c for c, n in A.x_ticks(d, xr1, xc0, xc1))
    sp = float(np.median(np.diff(xt)))
    zero = float(iy(0.0))
    im = image[..., :3].astype(int)
    m = A.colour(image, rgb, 45)
    m[:, : yc1 + 5] = False
    m[xr0 - 5:, :] = False
    sat = im.max(axis=2) - im.min(axis=2)
    grey = (sat < 25) & (im.max(axis=2) < 235)
    ink = im.min(axis=2) < 235
    found, offs = {}, []
    bars = A.runs(m.sum(axis=0) >= 3)
    wmax = max(b - a for a, b in bars)
    for a, b in bars:
        if b - a < 0.6 * wmax:
            continue
        ctr = (a + b) / 2.0
        k = int(np.argmin([abs(ctr - c) for c in xt])) + 1
        found[k] = (a, b)
        offs.append(ctr - xt[k - 1])
    off = float(np.median(offs))
    width = float(np.median([b - a for a, b in found.values()]))
    out = []
    for k, c in enumerate(xt, start=1):
        if k in found:
            a, b = found[k]
            cc = int(round((a + b) / 2.0))
            band = m[:, cc - 2:cc + 3].any(axis=1)
            rows = np.nonzero(band)[0]
            top, bot = int(rows.min()), int(rows.max())
            if zero - top >= bot - zero:
                end, sign = top, -1
            else:
                end, sign = bot, 1
            y = float(fy(end))
            dy = (3 + my) * per
            rec = {"x": float(k), "y": y, "lo": y - dy, "hi": y + dy, "px": [cc, end],
                   "note": f"bar end; y misfit {my:.2f} px"}
            # grey error bar beyond the end
            g = grey[:, cc - 3:cc + 4].any(axis=1)
            ext, gap = 0, 0
            for j in range(1, 200):
                r = end + sign * j
                if not 0 <= r < H:
                    break
                if g[r]:
                    ext, gap = j, 0
                else:
                    gap += 1
                    if gap > 15:
                        break
            if ext > 0:
                v1 = float(fy(end + sign * ext))
                v2 = 2 * y - v1
                vhi, vlo = max(v1, v2), min(v1, v2)
                rec.update({"bar_hi": vhi, "bar_lo": vlo,
                            "bar_hi_outer": vhi + (3 + my) * per, "bar_lo_outer": vlo - (3 + my) * per,
                            "px_lo": end - ext, "px_hi": end + ext})
                rec["note"] += f"; SD bar shows {ext} px beyond the bar end, the hidden end mirrored"
            else:
                rec["note"] += "; SD bar hidden (at most 3 px)"
            out.append(rec)
        else:
            cc = int(round(c + off))
            hw = max(3, int(width / 4))
            col = ink[:, cc - hw:cc + hw + 1].any(axis=1)
            got = A.centre_run(col, zero, 80)
            if got is None:
                # no bar drawn at all (a zero-height bar leaves no ink): the position is left out
                continue
            row, a, b = got
            y = float(fy(row))
            out.append({"x": float(k), "y": y, "lo": float(fy(b + 1 + my)), "hi": float(fy(a - 1 - my)),
                        "px": [cc, row],
                        "note": f"hairline bar ({b - a + 1} px) at this colour's offset; its colour not resolvable"})
    return out
