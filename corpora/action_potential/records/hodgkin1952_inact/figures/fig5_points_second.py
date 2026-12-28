"""Fig. 5, second reading: the nine open circles on the right-hand (h) scale.

The h scale is fitted to the nine right-hand ticks 0.1-0.9; the V scale to the eleven abscissa ticks. The
drawing is slightly out of square, so a circle is carried to the right-hand axis along the local slope of
the drawn horizontals (upper dashed line, middle dashed line, abscissa), and to the abscissa along the local
slope of the drawn verticals (left axis, dashed V = 0 line, right axis).
"""
import numpy as np
from scipy import ndimage

H_TICKS = [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]
V_TICKS = [-50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50]


def _groups(on):
    """(first, last) of each run of True."""
    edges = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    return list(zip(edges[::2], edges[1::2] - 1))


def _line(dark, along, lo, hi, start, stop, thick):
    """Robust straight line through the middles of short dark runs across a band: position = a + b * along."""
    pts = []
    for s in range(start, stop):
        band = dark[lo:hi, s] if along == "col" else dark[s, lo:hi]
        runs = [g for g in _groups(band) if g[1] - g[0] + 1 <= thick]
        if len(runs) == 1:
            pts.append((s, lo + sum(runs[0]) / 2))
    p = np.array(pts, float)
    for _ in range(6):
        b, a = np.polyfit(p[:, 0], p[:, 1], 1)
        r = np.abs(p[:, 1] - a - b * p[:, 0])
        p = p[r <= max(3.0, 2.5 * np.median(r))]
    return a, b


def _ticks(profile, need, offset):
    """Middles of the dark runs of a strip just inside an axis."""
    mids = [offset + (g[0] + g[1]) / 2 for g in _groups(profile) if 5 <= g[1] - g[0] + 1 <= 24]
    if len(mids) != need:
        raise ValueError(f"expected {need} ticks, found {len(mids)}: {mids}")
    return np.array(mids)


def calibrate(image):
    dark = image[..., :3].mean(axis=2) < 128
    # drawn horizontals: row = a + b * column
    top = _line(dark, "col", 130, 175, 250, 1700, 20)
    mid = _line(dark, "col", 865, 915, 240, 2300, 20)
    base = _line(dark, "col", 1935, 1985, 700, 2330, 20)
    # drawn verticals: column = a + b * row
    left = _line(dark, "row", 185, 230, 300, 1900, 26)
    zero = _line(dark, "row", 1265, 1305, 160, 1900, 20)
    right = _line(dark, "row", 2345, 2390, 200, 1900, 26)

    ref = right[0] + right[1] * 1000                       # column of the right-hand axis
    h_strip = dark[200:1900, int(ref) - 28:int(ref) - 18].mean(axis=1) > 0.6
    dash = int(mid[0] + mid[1] * ref) - 200                # the middle dashed line reaches the axis: not a tick
    h_strip[dash - 9:dash + 10] = False
    h_px = _ticks(h_strip, 9, 200)
    base_row = base[0] + base[1] * 1290

    def strip(start, stop, up, down):
        """Dark columns of a strip `up` to `down` px above the middle of the abscissa line."""
        at_row = [int(round(base[0] + base[1] * c)) for c in range(start, stop)]
        return np.array([dark[r - up:r - down, c].mean() > 0.6 for c, r in zip(range(start, stop), at_row)])

    # the curve runs across the ticks -40 (seen above the curve) and -30 (seen below the circle and the curve)
    v_px = np.concatenate([_ticks(strip(330, 480, 26, 18), 1, 330), _ticks(strip(530, 610, 42, 32), 1, 530),
                           _ticks(strip(710, 790, 18, 12), 1, 710), _ticks(strip(850, 2300, 26, 18), 8, 850)])

    hp = np.polyfit(h_px, H_TICKS, 1)
    vp = np.polyfit(v_px, V_TICKS, 1)
    # slope of the horizontals as a function of the row, of the verticals as a function of the column
    rows = [top[0] + top[1] * 1290, mid[0] + mid[1] * 1290, base_row]
    slope_h = np.polyfit(rows, [top[1], mid[1], base[1]], 1)
    cols = [v[0] + v[1] * 1000 for v in (left, zero, right)]
    slope_v = np.polyfit(cols, [left[1], zero[1], right[1]], 1)
    return {"dark": dark, "hp": hp, "vp": vp, "ref": ref, "tick_row": base_row - 22,
            "slope_h": slope_h, "slope_v": slope_v, "h_px": h_px, "v_px": v_px,
            # the abscissa (0) and the upper dashed line (1.0) were not fitted: their miss counts as misfit
            "h_misfit": float(max(np.max(np.abs(np.polyval(hp, h_px) - H_TICKS)),
                                  abs(np.polyval(hp, base[0] + base[1] * ref)),
                                  abs(np.polyval(hp, top[0] + top[1] * ref) - 1))),
            "v_misfit": float(np.max(np.abs(np.polyval(vp, v_px) - V_TICKS))),
            "lines": {"top": top, "mid": mid, "base": base, "left": left, "zero": zero, "right": right}}


def circles(dark):
    """Centres of the round white holes inside the plot box, left to right: (column, row, area)."""
    labels, _ = ndimage.label(~dark)
    out = []
    for i, (sr, sc) in enumerate(ndimage.find_objects(labels), start=1):
        if sc.start < 230 or sc.stop > 2330 or sr.start < 120 or sr.stop > 1960:
            continue
        height, width = sr.stop - sr.start, sc.stop - sc.start
        if not (14 <= height <= 40 and 14 <= width <= 40):
            continue
        hole = labels[sr, sc] == i
        area = int(hole.sum())
        if area < 0.6 * height * width:
            continue
        cy, cx = ndimage.center_of_mass(hole)
        out.append((sc.start + cx, sr.start + cy, area, width, height))
    return sorted(out)


def read(image, at):
    c = calibrate(image)
    found = circles(c["dark"])
    if len(found) != 9:
        raise ValueError(f"expected 9 circles, found {len(found)}: {found}")
    h_per_px, v_per_px = abs(c["hp"][0]), abs(c["vp"][0])
    out = []
    for col, row, _, width, height in found:
        carry_h = np.polyval(c["slope_h"], row) * (c["ref"] - col)
        carry_v = np.polyval(c["slope_v"], col) * (c["tick_row"] - row)
        h = float(np.polyval(c["hp"], row + carry_h))
        v = float(np.polyval(c["vp"], col + carry_v))
        # 95% interval: tick misfit, centre of the hole (2 px, plus how far it is from round), a quarter of the carry
        centre = 2 + abs(width - height) / 2
        half = float(np.sqrt(c["h_misfit"] ** 2 + (centre * h_per_px) ** 2 + (carry_h * h_per_px / 4) ** 2))
        half_v = float(np.sqrt(c["v_misfit"] ** 2 + (centre * v_per_px) ** 2 + (carry_v * v_per_px / 4) ** 2))
        out.append({"x": v, "y": h, "lo": h - half, "hi": h + half, "px": [float(col), float(row)],
                    "px_lo": float(row - half / h_per_px), "px_hi": float(row + half / h_per_px),
                    "note": f"centre of the open circle; V +/- {half_v:.2f} mV"})
    return out
