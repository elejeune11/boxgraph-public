"""Fig. 5B (p. 9): the two asterisks, black (in region 2) and gray (in region 3), as points ([Ligand], Kon).

Axes (both log10) as in fig5b_boundary: x ticks 10^1-10^4, y ticks 10^(1/2), 10^0, 10^(-1/2), 10^-1.
Points: the gray asterisk is the largest connected component of light-gray ink (gray level 140-215,
eroded 3 x 3 against antialiased black edges). The black asterisk is found among the connected
components of dark ink (gray < 100) inside the plot that are neither the long curve and axes (wider
than 300 px) nor dots of the dotted lines (under 20 px tall): these are the region digits 1-4, which
share one column, and the asterisk, which is the component whose centre column lies farthest from the
digits' median column. Each value is the centre of the component's bounding box; the interval is the
box itself (the glyph's extent), widened by the calibration misfit. Points are returned black first,
then gray.
"""
import numpy as np
from scipy import ndimage
from boxgraph.digitize import Axis, find_axes


def _box_reading(xa, ya, sl, mx, my, note):
    rs, cs = sl
    r0, r1, c0, c1 = rs.start, rs.stop, cs.start, cs.stop
    pc, pr = (c0 + c1) / 2, (r0 + r1) / 2
    lo_px, hi_px = r0 - my, r1 + my
    a, b = ya.to_value(lo_px), ya.to_value(hi_px)
    return {"x": xa.to_value(pc), "y": ya.to_value(pr), "lo": min(a, b), "hi": max(a, b),
            "px": [pc, pr], "px_lo": lo_px, "px_hi": hi_px,
            "note": f"{note}; glyph box columns {c0}-{c1}, rows {r0}-{r1}; x interval "
                    f"{xa.to_value(c0 - mx):.4g}-{xa.to_value(c1 + mx):.4g}"}


def read(image, at):
    f = find_axes(image)
    xt, yt = sorted(f.x_ticks), sorted(f.y_ticks)
    if len(xt) != 4 or len(yt) != 4:
        raise ValueError(f"tick count {len(xt)}, {len(yt)}")
    xa = Axis("log10", list(zip(xt, [1e1, 1e2, 1e3, 1e4])))
    ya = Axis("log10", list(zip(yt, [10 ** 0.5, 1.0, 10 ** -0.5, 0.1])))
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    gray = image.astype(float).mean(axis=2)
    inside = np.zeros(gray.shape, bool)
    inside[: int(f.x_axis_row - 6), int(f.y_axis_col + 25):] = True
    dark = (gray < 100) & inside
    lab, n = ndimage.label(dark)
    cands = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w > 300 or h < 20:
            continue
        cands.append(sl)
    if len(cands) < 3:
        raise ValueError("expected the region digits and the asterisk")
    cols = np.array([(s[1].start + s[1].stop) / 2 for s in cands])
    med = float(np.median(cols))
    star = cands[int(np.argmax(np.abs(cols - med)))]
    out = [_box_reading(xa, ya, star, mx, my, "black asterisk")]
    light = ndimage.binary_erosion((gray > 140) & (gray < 215) & inside, structure=np.ones((3, 3), bool))
    lab2, n2 = ndimage.label(light)
    if n2 == 0:
        raise ValueError("no gray asterisk")
    sizes = ndimage.sum(light, lab2, range(1, n2 + 1))
    k = int(np.argmax(sizes)) + 1
    sl = ndimage.find_objects(lab2)[k - 1]
    sl = (slice(sl[0].start - 1, sl[0].stop + 1), slice(sl[1].start - 1, sl[1].stop + 1))
    out.append(_box_reading(xa, ya, sl, mx, my, "gray asterisk"))
    return out
