"""Fig. 6 (p. 10), bottom row: histograms of tissue PO2, relative frequency in ten bins of
10 mmHg from 0 to 100 mmHg. The panels are a raster image embedded at about 300 dpi; at the
1200 dpi rendering one image pixel is about four rendered pixels.

Calibration: the panel frame is found as the longest dark rows and columns; the y axis from the
tick marks left of the frame (labels 0.00 to 0.30 in steps of 0.05), the x axis from the tick
marks below the frame (0 to 100 in steps of 20); a straight line is fitted to each.

Bars: each bin is read in the column at its centre (5, 15, ..., 95 mmHg). Going up from the
bottom of the crop, the first dark band is the baseline (frame bottom, axis line and the bar's
bottom outline); above it either the grey fill of the bar follows, ending at the bar's dark top
outline, or (for a bar too low to show fill) the top outline is merged into the baseline band.
The bar's value is the centre of its top outline: the outline's own centre when it is separate,
otherwise the top edge of the merged band plus half the outline thickness measured on the other
bars. Interval: half the outline thickness, plus the calibration misfit, plus one image pixel
(four rendered pixels) for the raster's resolution.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _common as C  # noqa: E402

XL = [0, 20, 40, 60, 80, 100]
YL = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
RASTER_PX = 4.0


def _calibrate(image, open_right=False):
    g = image.astype(float).mean(axis=2)
    d = g < 128
    left, right, top, bottom, width = C.frame(d)
    xl = XL
    if open_right:
        # panel D: the raster is clipped at the right, with no right frame line and the 100 tick
        # cut off; the tallest bar edge would be taken for the frame. The plot ends where the top
        # frame line ends; the ticks 0 to 80 are used, the clipped edge is left out.
        right = float(np.nonzero(d[int(round(top))])[0].max()) - 20
        xl = XL[:-1]
    xt = C.ticks_below(d, bottom, width, left, right, depth=20)
    # the 0.00 tick lies a few pixels below the centre of the thick bottom band, so the search
    # window is widened by one frame-line width
    yt = C.ticks_left(d, left, width, top - width, bottom + width, depth=10)
    xa, xb, xm = C.fit_axis(xt, xl)
    ya, yb, ym = C.fit_axis(sorted(yt, reverse=True), YL)
    return {"g": g, "d": d, "left": left, "right": right, "top": top, "bottom": bottom,
            "width": width, "xa": xa, "xb": xb, "xmis": xm, "ya": ya, "yb": yb, "ymis": ym}


def _column(cal, col):
    """(top edge of baseline band, outline rows (o0, o1) or None) in one column."""
    d = cal["d"][:, col]
    row = int(cal["bottom"] + 3 * cal["width"])
    while row > cal["top"] and not d[row]:  # below the band (tick-free column): find the band
        row -= 1
    while row > cal["top"] and d[row]:  # the baseline band
        row -= 1
    band_top = row + 1
    g = cal["g"][:, col]
    # grey fill (not white, not dark) directly above the band, over at least two image pixels
    # (one anti-aliased image pixel at the band's edge is not fill)
    if not all(140 <= v < 235 for v in g[row - 8:row + 1]):
        return band_top, None
    while row > cal["top"] and not d[row]:  # grey fill (and the anti-aliased edge)
        row -= 1
    o1 = row
    while row > cal["top"] and d[row]:
        row -= 1
    return band_top, (row + 1, o1)


def read(image, at, open_right=False):
    cal = _calibrate(image, open_right)
    cols = {}
    thick = []
    for x in at:
        col = int(round(C.col_of(cal, float(x))))
        band_top, outline = _column(cal, col)
        cols[x] = (col, band_top, outline)
        if outline is not None:
            thick.append(outline[1] - outline[0] + 1)
    t = float(np.median(thick)) if thick else cal["width"]
    out = []
    for x in at:
        col, band_top, outline = cols[x]
        if outline is not None:
            prow = 0.5 * (outline[0] + outline[1])
            how = f"top outline rows {outline[0]}-{outline[1]}"
        else:
            prow = band_top + 0.5 * t
            how = f"no fill above the baseline: outline merged into it, top edge row {band_top}"
        epx = 0.5 * t + cal["ymis"] + RASTER_PX
        y = C.val_y(cal, prow)
        lo, hi = sorted([C.val_y(cal, prow + epx), C.val_y(cal, prow - epx)])
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(col), float(prow)], "px_lo": float(prow - epx),
                    "px_hi": float(prow + epx),
                    "note": f"{how}; outline {t:.0f} px; misfit x {cal['xmis']:.1f} px, y {cal['ymis']:.1f} px"})
    return out
