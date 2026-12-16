"""Fig. 9F, G (p. 14): circles whose areas represent numbers of candidate neurons, one row per grid
value of a conductance; a black disc (earlier search step) with a white disc inside it (later step),
and a scale circle printed with its count (10,000 in F, 100 in G).

Discs: dark ink is gray < 128 (the half-intensity edge). Connected dark components whose bounding
box is at least 60 px, nearly square (sides within 10%), whose filled area is at least 85% of the
inscribed circle of the box and whose ink covers at least 75% of it (the white discs cover at most
6%; a letter o is a ring) are discs; other components (the printed numbers and the axis title)
are not. The lowest disc is the scale circle (printed below the column, with its count, `ref`);
the others, from the top, carry the printed row labels in order (`at`). A disc's area is its pixel
count with holes filled; the white disc's area is the area of the holes inside it. Count = ref *
area / area of the scale circle. 95% interval: the edge position +-2 px (EDGE: the page is a scan of print, whose
ink spread grows black discs and shrinks white ones by an unknown pixel or two) on the disc and on
the scale circle (relative area error 2 EDGE / r for each, added in quadrature). A row without a
white disc reads 0, up to the area of a 1-px-radius disc.
"""
import numpy as np
from scipy import ndimage as ndi

EDGE = 2.0   # px: the edge of a printed, scanned disc is uncertain by the ink spread of the print


def discs(image):
    g = image[..., :3].astype(float).mean(axis=2)
    d = g < 128
    lab, n = ndi.label(d)
    out = []
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if min(h, w) < 60 or abs(h - w) > 0.1 * max(h, w):
            continue
        comp = lab[sl] == k
        filled = ndi.binary_fill_holes(comp)
        if filled.sum() < 0.85 * np.pi / 4 * h * w or comp.sum() < 0.75 * filled.sum():
            continue     # not round, or a ring (a letter o) rather than a disc
        holes = filled & ~comp
        out.append({"row": (sl[0].start + sl[0].stop) / 2, "col": (sl[1].start + sl[1].stop) / 2,
                    "area": float(filled.sum()), "hole": float(holes.sum())})
    return sorted(out, key=lambda c: c["row"])


def read_circles(image, at, ref, which):
    ds = discs(image)
    scale, rows = ds[-1], ds[:-1]
    r_ref = np.sqrt(scale["area"] / np.pi)
    out = []
    if len(rows) != len(at):
        return [{"x": float(a), "y": None, "note": "%d discs for %d labels" % (len(rows), len(at))} for a in at]
    for a, c in zip(at, rows):
        A = c["area"] if which == "outer" else c["hole"]
        if A <= 0:
            hi = ref * np.pi / scale["area"]
            out.append({"x": float(a), "y": 0.0, "lo": 0.0, "hi": float(hi), "px": [c["col"], c["row"]],
                        "note": "no white disc in this row"})
            continue
        r = np.sqrt(A / np.pi)
        y = ref * A / scale["area"]
        rel = np.hypot(2.0 * EDGE / r, 2.0 * EDGE / r_ref)
        out.append({"x": float(a), "y": float(y), "lo": float(y * (1 - rel)), "hi": float(y * (1 + rel)),
                    "px": [c["col"], c["row"]],
                    "note": "disc radius %.1f px, scale circle radius %.1f px" % (r, r_ref)})
    return out
