"""Fig. 3(b) (p. 4): stability diagram, K/(N k_b) against v0/v_beta.

x axis: major ticks labelled 40, 80, 120; y axis: major ticks labelled 0.03, 0.06, 0.09 from
the bottom. Line colours from the crop's colour histogram (the legend's swatches are drawn
in purer tones and lie above the curves): olive r_on = 5, purple-red r_on = 1, blue r_on = 0.1.
The two dots at K/(N k_b) ~ 0.05 are the parameters of the two traces of Fig. 3(c).
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_sens", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

OLIVE = (152, 136, 56)
RED = (152, 56, 120)
BLUE = (56, 56, 152)


def setup(img):
    return S.calibrate(img, [40.0, 80.0, 120.0], [0.03, 0.06, 0.09], major_len=18)


def curve(img, at, rgb, start_x, note):
    """The line of colour rgb, traced from its lowest run at x = start_x (the dots of the
    same colours are removed first by keeping only thin parts)."""
    ax, xax, yax = setup(img)
    m = S.color_mask(img, rgb, 50.0)
    m = m & ~S.ndimage.binary_dilation(S.opened(m, 9), iterations=3)
    rmin, rmax = int(ax["ytop"]), int(ax["row_top"]) - 1
    cmin, cmax = int(ax["col_right"]) + 2, int(ax["xmax"])
    c0 = int(round(xax.pixel(start_x)))
    runs = S.column_runs(m, c0, rmin, rmax)
    path = S.trace(m, c0, runs[-1][0], cmin, cmax, rmin, rmax)
    return S.read_path(path, xax, yax, at, note)


def dots(img):
    """The two filled dots (purple-red and blue): blobs that survive an opening that removes
    the lines."""
    ax, xax, yax = setup(img)
    out = []
    for rgb, name in ((RED, "purple-red dot (stable trace of Fig. 3c)"), (BLUE, "blue dot (unstable trace of Fig. 3c)")):
        m = S.opened(S.color_mask(img, rgb, 50.0), 9)
        bs = [b for b in S.blobs(m) if b["area"] > 400 and 0.75 < b["w"] / b["h"] < 1.33]
        for b in bs:
            out.append(S.marker_reading(b, xax, yax, name))
    return sorted(out, key=lambda r: r["x"])
