"""FI-curve panels of the Connor-Stevens model (Fig. 2A Left and Right, page 2; also Fig. 4B, page 4; 1200 dpi):
shared code that reads three features of every curve in a panel, the curves taken left to right in the
order of their labels (the `at` values, the gA or gCa of each curve, as printed above the curves):

- "threshold": the applied current at which the curve leaves 0 Hz: the column of its dashed vertical line,
  or, for a curve that rises from the axis without one, the column of its lowest part;
- "fmin": the firing frequency at the lower end of the solid curve (the minimum frequency); a curve that
  reaches the axis reads 0, with an interval up to the height of its lowest visible pixel;
- "i130": the applied current at which the curve crosses the dotted line labelled 130 (Hz).

Calibration, all from the image (no tick marks are drawn):
- y: 0 is the axis line (the row with the most ink, coloured or black; the label 0 is centred on it),
  130 the dotted brown line labelled 130, 200 the centre of the label 200; a straight line is fitted
  through the three and its largest misfit is added to every frequency interval;
- x: the panel prints only the two end labels (e.g. -10 and 80). Two readings are possible and the
  interval covers both: (a) the centres of the two labels; (b) the y axis line at the left value and
  the centre of the right label. The value is their mean.
The curves: saturated (coloured) pixels, the axis band removed, bridged across the dotted 130 line (its
rows are filled in columns coloured 16 px above and below it) and joined with the large brown dots (points a-e) that sit on some crossings; every connected
piece taller than 200 px is a solid curve, ordered by its column at the 130 line. Dashes are the small
coloured pieces below a curve's lower end. Intervals add the line's half width (12 px for curves, 8 px for
dashes) to the calibration spread.
"""
import numpy as np
from scipy import ndimage


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def calibrate(image, right_value, left_value):
    rgb = image[..., :3].astype(int)
    H, W = rgb.shape[:2]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dark = mx < 90
    sat = (mx - mn) > 40
    ink = dark | sat
    cs = dark.sum(axis=0)
    y_axis = float(np.mean([c for c in np.nonzero(cs > 0.5 * cs.max())[0] if abs(c - cs.argmax()) < 15]))
    rs = ink[:, int(y_axis) + 10:].sum(axis=1)
    axis_row = float(np.mean([r for r in np.nonzero(rs > 0.8 * rs.max())[0] if abs(r - rs.argmax()) < 20]))
    brown = (rgb[..., 0] > rgb[..., 1]) & (rgb[..., 1] > rgb[..., 2]) & (rgb[..., 0] - rgb[..., 2] > 15) & \
            (rgb[..., 0] - rgb[..., 2] < 60) & (mx < 170)
    br = brown[:, int(y_axis) + 10:].sum(axis=1)
    # the dotted 130 line, where the panel has one (Fig. 2A); Fig. 4B has none
    r130 = None
    if br.max() > 0.2 * W:
        r130 = float(np.mean([r for r in np.nonzero(br > 0.6 * br.max())[0] if abs(r - br.argmax()) < 12]))
    # y labels: dark glyph runs left of the y axis, taller than 60 px; the topmost is 200
    idx = np.nonzero(dark[:, 0:int(y_axis) - 20].any(axis=1))[0]
    labs = [(g[0] + g[-1]) / 2.0 for g in _groups(idx, 3) if g[-1] - g[0] > 60]
    lab200 = min(labs)
    if r130 is not None:
        rows_px, vals = [axis_row, r130, lab200], [0.0, 130.0, 200.0]
        fy = np.polyfit(rows_px, vals, 1)
        ymis = float(np.max(np.abs(np.polyval(fy, rows_px) - vals)))
    else:
        # 0 at the axis line, 200 at its label; the alternative puts 0 at the centre of the label 0
        lab0 = min(labs, key=lambda r: abs(r - axis_row))
        fy = np.polyfit([axis_row, lab200], [0.0, 200.0], 1)
        fb = np.polyfit([lab0, lab200], [0.0, 200.0], 1)
        ymis = float(abs(np.polyval(fb, axis_row)))
    # x labels: dark ink below the axis, grouped with gaps up to 45 px; first and last groups
    cols = np.nonzero(dark[int(axis_row) + 55:min(H, int(axis_row) + 200), :].any(axis=0))[0]
    xl = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 45) if g[-1] - g[0] > 20]
    xa = np.polyfit([xl[0], xl[-1]], [left_value, right_value], 1)
    xb = np.polyfit([y_axis, xl[-1]], [left_value, right_value], 1)
    return {"fy": fy, "ymis": ymis, "xa": xa, "xb": xb, "axis_row": axis_row, "r130": r130, "y_axis": y_axis,
            "sat": sat, "brown": brown,
            "desc": (f"y: axis row {axis_row:.1f}, 130 line row {r130 if r130 is None else round(r130, 1)}, "
                     f"label 200 at row {lab200:.0f} "
                     f"(misfit {ymis:.2f} Hz); x: labels at cols {xl[0]:.0f}/{xl[-1]:.0f}, y axis col {y_axis:.0f}")}


def _pieces(cal):
    sat = cal["sat"].copy()
    ar = int(round(cal["axis_row"]))
    sat[ar - 22:, :] = False  # the axis band and below
    sat[:, :int(cal["y_axis"]) + 10] = False
    # bridge the dotted 130 line: fill its rows in columns that are coloured just above and just below it
    closed = sat.copy()
    if cal["r130"] is not None:
        r = int(round(cal["r130"]))
        bridge = sat[r - 16, :] & sat[r + 16, :]
        closed[r - 16:r + 17, :] |= bridge[None, :]
    lab_b, nb = ndimage.label(cal["brown"])
    big_brown = np.zeros_like(sat)
    for i, sl in enumerate(ndimage.find_objects(lab_b), start=1):
        if (sl[0].stop - sl[0].start) > 40 and (sl[1].stop - sl[1].start) > 40:
            big_brown[sl] |= lab_b[sl] == i
    mask = closed | big_brown
    mask[ar - 22:, :] = False
    lab, n = ndimage.label(mask)
    curves, dashes = [], []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        rr, cc = np.nonzero(lab[sl] == i)
        rr, cc = rr + sl[0].start, cc + sl[1].start
        r130 = cal["r130"]
        if h > 200 and (r130 is None or (rr.max() > r130 + 40 and rr.min() < r130 - 40)):
            curves.append((rr, cc))
        elif 25 < h < 200 and w < 40 and rr.min() > (r130 if r130 is not None else cal["axis_row"] / 2):
            dashes.append((rr, cc))

    def col_at_130(c):
        rr, cc = c
        if cal["r130"] is None:
            return float(cc.mean())
        sel = np.abs(rr - cal["r130"]) <= 40
        return float(cc[sel].mean())
    curves.sort(key=col_at_130)
    return curves, dashes, col_at_130


def _xval(col, cal, err_px):
    va = float(np.polyval(cal["xa"], col))
    vb = float(np.polyval(cal["xb"], col))
    per = max(abs(cal["xa"][0]), abs(cal["xb"][0]))
    return (va + vb) / 2.0, min(va, vb) - err_px * per, max(va, vb) + err_px * per


def read_feature(image, at, feature, left_value, right_value):
    cal = calibrate(image, right_value, left_value)
    curves, dashes, col_at_130 = _pieces(cal)
    out = []
    if len(curves) != len(at):
        return [{"x": g, "y": None, "note": f"found {len(curves)} curves, expected {len(at)}"} for g in at]
    per_row = abs(cal["fy"][0])
    for g, (rr, cc) in zip(at, curves):
        # a dash drawn touching the curve's lower end is part of the same piece: dashes are 16 px wide,
        # the solid curve 23 px or more, so the curve's lower end is the lowest row wider than 20 px
        rows = np.unique(rr)
        width = {int(r): int(cc[rr == r].max() - cc[rr == r].min() + 1) for r in rows}
        wide = [r for r in rows if width[int(r)] > 20]
        bottom = int(max(wide))
        attached = (rr > bottom)
        sel = (rr >= bottom - 20) & (rr <= bottom)
        bcol = float(cc[sel].mean())
        extra = [(rr[attached], cc[attached])] if attached.any() else []
        if feature == "i130":
            col = col_at_130((rr, cc))
            y, lo, hi = _xval(col, cal, 12.0)
            out.append({"x": g, "y": y, "lo": lo, "hi": hi, "px": [col, cal["r130"]],
                        "note": f"crossing at col {col:.0f}; {cal['desc']}"})
        elif feature == "fmin":
            f = float(np.polyval(cal["fy"], bottom))
            reaches_axis = bottom >= cal["axis_row"] - 30
            if reaches_axis:
                y, lo, hi = 0.0, 0.0, f + 12 * per_row + cal["ymis"]
            else:
                y, lo, hi = f, f - 12 * per_row - cal["ymis"], f + 12 * per_row + cal["ymis"]
            out.append({"x": g, "y": y, "lo": lo, "hi": hi, "px": [bcol, float(bottom)],
                        "note": ("reaches the axis; " if reaches_axis else "") + f"lower end row {bottom}; {cal['desc']}"})
        elif feature == "threshold":
            below = extra + [d for d in dashes if abs(d[1].mean() - bcol) < 60 and d[0].min() > bottom - 30]
            if below:
                col = float(np.mean(np.concatenate([d[1] for d in below])))
                err, how = 8.0, f"{len(below)} dashes"
            else:
                col, err, how = bcol, 12.0, "foot of the curve"
            y, lo, hi = _xval(col, cal, err)
            out.append({"x": g, "y": y, "lo": lo, "hi": hi, "px": [col, cal["axis_row"] - 40],
                        "note": f"{how} at col {col:.0f}; {cal['desc']}"})
    return out
