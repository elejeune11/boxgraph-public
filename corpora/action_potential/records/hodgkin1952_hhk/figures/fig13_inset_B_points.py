"""Fig. 13 (p. 16), inset: the filled circles of curve B ('steady state') near the origin, drawn with a
tenfold vertical scale. Same crop as the main-panel readings (600 dpi).

Calibration in _fig13.py, restricted to the inset's box (right of the main ordinate, above the main
abscissa): x ticks every 10 mV (labels -30 and +30 mV, third tick either side of the origin), y ticks
every 10 uA/cm2 (top tick labelled 50 uA/cm2, the fifth above the origin; two ticks below). The inset's
own axes are found as the darkest row and column inside that box. Filled circles are what survives an
opening with a 17 px disk. Circles that overlap one another or the axes near the origin merge into one
blob and are dropped by the size filter (only blobs of a single dot's size are kept).
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

BOX = (1090, 20, 1500, 480)   # crop pixels holding the inset (found on the 600 dpi render)


def inset_panel(image):
    cal = _f.calibrate(image, y_step=10.0, x_step=10.0, box=BOX, extra=3)
    c0, r0, c1, r1 = BOX

    def inside(c, r):
        return c0 <= c <= c1 and r0 <= r <= r1

    return cal, inside


def inset_dots(dark, inside, min_d=17):
    """Blobs that survive the opening and are round (sides within 30%) and of a single dot's area
    (0.6-1.6 times the median round blob). In the inset too few dots are isolated for the main panel's
    'bigger half' rule, which takes two-dot blobs as the typical size."""
    import numpy as np
    from scipy import ndimage as ndi
    yy, xx = np.mgrid[:min_d, :min_d]
    disk = (yy - min_d // 2) ** 2 + (xx - min_d // 2) ** 2 <= (min_d / 2) ** 2
    lab, n = ndi.label(ndi.binary_opening(dark, structure=disk))
    comps = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        c, r = float(cc.mean()), float(rr.mean())
        h, w = int(np.ptp(rr)) + 1, int(np.ptp(cc)) + 1
        if inside(c, r) and max(h, w) <= 1.3 * min(h, w):
            comps.append((c, r, rr.size, h, w))
    if not comps:
        return []
    med = float(np.median([q[2] for q in comps]))
    return [q for q in comps if 0.6 * med <= q[2] <= 1.6 * med]


def read(image, at):
    cal, inside = inset_panel(image)
    pts = inset_dots(cal["dark"], inside)
    return _f.readings(cal, pts, "filled circle (curve B, inset)")
