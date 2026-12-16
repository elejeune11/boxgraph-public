"""Fig. 6 (PDF p. 6): segmental 82Rb K1 against segmental 13N-ammonia flow in CAD subjects.
Solid black line: the healthy-volunteer best fit (Eq. 4, a = 0.77, b = 0.63); green line: the
best fit to the CAD data (its parameters are not printed). Dotted grey: 95% confidence bounds;
black dash-dot: 95% prediction bounds, about 0.5 ml/min/g above and below. See _lortie.py.

The green line is the pixels whose G exceeds R and B (read_line). The black line is the dark
colourless ink; in each column it is searched only within 250 px (about 0.27 ml/min/g) of the
green line's row in that column, read from the image first, so the dash-dot bounds (about 460
px away) are never taken. Where the green is drawn over the black (MBF under about 1.3) the
black is hidden and not read.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig", Path(__file__).with_name("_lortie.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [0, 1, 2, 3, 4]
Y_LABELS = [0, 1, 2, 3, 4]
BAND = 250


def green(image, at):
    cal = F.calibrate(image, X_LABELS, Y_LABELS)
    return F.read_line(image, cal, F.hue_mask(image, "green"), at)


def black(image, at):
    cal = F.calibrate(image, X_LABELS, Y_LABELS)
    g = F.read_line(image, cal, F.hue_mask(image, "green"), at)
    m = F.black_mask(image)
    out = []
    for x, gp in zip(at, g):
        if gp.get("y") is None:
            out.append({"x": float(x), "y": None, "note": "green line not found to place the search band"})
            continue
        row = gp["px"][1]
        r = F.read_line(image, cal, m, [x], band=(int(row - BAND), int(row + BAND)), skip_ticks=True)[0]
        out.append(r)
    return out
