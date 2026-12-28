"""Fig. 4, second reading of the beta_n markers (filled symbols, x, + and half-filled circle).

Many markers overlap each other and the drawn curves, so each is located by sliding the outline of its own
symbol (cut from an isolated example in the same panel or its legend) over the image near a rough pixel
position, and keeping the place where the outline lies on the ink's edges and its inside is black.
A marker that stands alone is read at the centroid of its ink. The value of a marker is its area centroid.
"""

import numpy as np
from scipy import ndimage

# Isolated examples of each symbol: (left, top, right, bottom) in crop pixels.
EXAMPLES = {
    "circle": (3450, 695, 3546, 790),
    "square": (3450, 422, 3538, 508),
    "triangle": (2320, 2740, 2416, 2822),
    "diamond": (3392, 2570, 3490, 2672),
    "x": (4736, 2516, 4840, 2612),
    "plus": (3450, 1046, 3566, 1155),
    "half": (3464, 1148, 3562, 1242),
}
SCALES = {
    "circle": (0.96, 1.0),
    "square": (0.93, 0.97, 1.0),
    "triangle": (0.94, 1.0, 1.05),
    "inverted": (0.94, 1.0, 1.05),
    "diamond": (1.0, 1.05, 1.1),
}
AXON = {"inverted": 15, "square": 17, "diamond": 18, "circle": 20, "triangle": 21, "x": 23, "plus": 24, "half": 26}
# Where to look for each marker, by eye on the enlarged crop (column, row); refined below on the image.
SEEDS = {
    "circle": [(450, 2970), (831, 2953), (1217, 2938), (1623, 2900), (2003, 2884), (2391, 2897)],
    "square": [(545, 2951), (801, 2942), (1120, 2902), (1443, 2893), (1800, 2875), (2121, 2862), (2473, 2847),
               (2638, 2856), (2806, 2852), (2991, 2847), (3233, 2761), (3340, 2756)],
    "triangle": [(573, 2980), (663, 2958), (850, 2915), (1040, 2900), (1224, 2900), (1613, 2833), (1992, 2828),
                 (2369, 2789), (2724, 2776), (3138, 2727)],
    "diamond": [(900, 2918), (1240, 2856), (2610, 2825), (2764, 2812), (2940, 2804), (3112, 2786), (3279, 2741),
                (3441, 2620), (3620, 2620)],
    "inverted": [(1143, 2935), (2726, 2852), (2937, 2840), (3084, 2798), (3621, 2697), (5090, 2260)],
    "x": [(4400, 2686), (4788, 2562)],
    "plus": [(4400, 2648)],
    "half": [(4374, 2713)],
}  # fmt: skip
REACH = 12  # search distance, px


def _centers(mask):
    lab, n = ndimage.label(mask)
    return [(float(np.mean(np.flatnonzero(lab == i))), int((lab == i).sum())) for i in range(1, n + 1)]


def _calibrate(ink):
    """x: linear through the ticks -110..50; y: the 0, 0.1, ..., 1.0 ticks on both side axes."""
    col = [c for c, w in _centers(ink[2996:3026].mean(axis=0) > 0.9) if 14 <= w <= 30 and 450 < c < 4950]
    first = col[0]  # -110
    step = (col[-1] - first) / 16  # 50 is 16 steps on
    k = np.round((np.array(col) - first) / step)
    vx = -110 + 10 * k
    fx = np.polyfit(col, vx, 1)
    rx = np.array(col) - (vx - fx[1]) / fx[0]
    sides = []
    for c0, c1 in ((268, 282), (5108, 5122)):
        rows = [r for r, w in _centers(ink[:, c0:c1].mean(axis=1) > 0.9) if 10 <= w <= 32 and r > 200]
        base = rows[-1]
        want = [base - 270.4 * i for i in range(11)]
        rows = [min(rows, key=lambda r, w=w: abs(r - w)) for w in want]
        sides.append((0.5 * (c0 + c1), np.array(rows)))
    v = np.arange(11) / 10
    eq, val = [], []
    for c, rows in sides:
        eq += [[r, c, 1.0] for r in rows]
        val += list(v)
    fy, *_ = np.linalg.lstsq(np.array(eq), np.array(val), rcond=None)
    ry = (np.array(val) - np.array(eq) @ fy) / fy[0]
    return fx, rx, fy, ry, len(col)


def _template(ink, kind):
    x0, y0, x1, y1 = EXAMPLES["triangle" if kind == "inverted" else kind]
    lab, _ = ndimage.label(ink[y0:y1, x0:x1])
    m = lab == np.argmax(np.bincount(lab.ravel())[1:]) + 1
    m = m[::-1] if kind == "inverted" else m
    return np.pad(m, 6)


def _outline(m, scale):
    """Offsets from the centroid of the inside, the outline, and the outline's outward direction."""
    if scale != 1.0:
        m = ndimage.zoom(m.astype(float), scale, order=1) > 0.5
    c = np.array(ndimage.center_of_mass(m))
    inner = ndimage.binary_erosion(m, iterations=3)
    edge = m & ~ndimage.binary_erosion(m)
    soft = ndimage.gaussian_filter(m.astype(float), 2.5)
    g = -np.stack(np.gradient(soft), -1)
    p = np.argwhere(edge)
    d = g[edge]
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    return np.argwhere(inner) - c, p - c, d


def _fit(maps, ink, m, seed, scales):
    """The best place of the symbol near seed, and how far it can move before the match is clearly worse."""
    dist, near, gx = maps
    found = []
    for s in scales:
        inside, edge, d = _outline(m, s)
        for dy in range(-REACH, REACH + 1):
            for dx in range(-REACH, REACH + 1):
                o = np.array([seed[1] + dy, seed[0] + dx])
                q = np.rint(edge + o).astype(int)
                i = np.rint(inside + o).astype(int)
                e = near[:, q[:, 0], q[:, 1]]
                same = (gx[e[0], e[1]] * d).sum(axis=1) > 0.7
                hit = np.exp(-0.5 * (dist[q[:, 0], q[:, 1]] / 1.8) ** 2) * same
                white = 1 - ink[i[:, 0], i[:, 1]].mean()
                found.append((hit.mean() - 4 * white, o[1], o[0], hit.mean()))
    f = np.array(found)
    top = f[np.argmax(f[:, 0])]
    good = f[f[:, 0] >= top[0] - 0.12 * max(top[3], 0.3)]
    w = good[:, 0] - (top[0] - 0.12 * max(top[3], 0.3)) + 1e-6
    x, y = np.average(good[:, 1], weights=w), np.average(good[:, 2], weights=w)
    return x, y, np.abs(good[:, 1] - x).max(), np.abs(good[:, 2] - y).max(), top[3]


def read(image, at):
    ink = np.asarray(image)[..., :3].mean(axis=2) < 128
    fx, rx, fy, ry, _ = _calibrate(ink)
    # 95% of the axis fit: twice the rms misfit of the ticks
    cal_y = 2 * float(np.sqrt(np.mean(ry**2)))
    cal_x = 2 * float(np.sqrt(np.mean(rx**2)))
    edges = ink & ~ndimage.binary_erosion(ink)
    dist, near = ndimage.distance_transform_edt(~edges, return_indices=True)
    g = -np.stack(np.gradient(ndimage.gaussian_filter(ink.astype(float), 2.5)), -1)
    g /= np.linalg.norm(g, axis=2, keepdims=True) + 1e-9
    lab, _ = ndimage.label(ink)
    size = np.bincount(lab.ravel())
    out = []
    for kind, seeds in SEEDS.items():
        m = _template(ink, kind)
        for seed in seeds:
            i = lab[seed[1], seed[0]]
            if i and size[i] < 1.35 * m.sum():
                cy, cx = ndimage.center_of_mass(lab == i)
                ex = ey = 2.0
                how = "stands alone, centroid of its ink"
            else:
                cx, cy, ex, ey, seen = _fit((dist, near, g), ink, m, seed, SCALES.get(kind, (1.0,)))
                ex, ey = max(ex, 4.0), max(ey, 4.0)  # hand-drawn symbols differ in size and shape by this much
                how = f"overlapped, {100 * seen:.0f}% of its outline on an edge of the ink"
            # a triangle drawn by hand may be centred on its height rather than its area
            conv = 7.0 if kind in ("triangle", "inverted") else 2.0
            half = float(np.sqrt(ey**2 + conv**2 + cal_y**2))
            x = float(fx[0] * cx + fx[1])
            y = float(fy @ [cy, cx, 1.0])
            h = abs(float(fy[0])) * half
            out.append({"x": x, "y": y, "lo": y - h, "hi": y + h, "px": [float(cx), float(cy)],
                        "px_lo": float(cy - half), "px_hi": float(cy + half),
                        "note": f"axon {AXON[kind]}; {how}; x +/- {abs(fx[0]) * np.hypot(ex, cal_x):.1f} mV"})  # fmt: skip
    return sorted(out, key=lambda p: (p["x"], p["y"]))
