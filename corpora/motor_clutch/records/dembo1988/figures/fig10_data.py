"""Fig. 10 (p. 24): the 36 measured points (Atherton & Born 1973): mean granulocyte rolling velocity
against mean blood flow velocity, one filled dot per venule.

Calibration (see _lib.py): y ticks point right from the left axis; the ticks labelled 60, 40 and
20 are used. x ticks point up from the bottom axis; those labelled 800, 1600, 2400 and 3200 are
used. Dots: filled_blobs (cores of ink thicker than the fitted curve; overlapping dots give two
centres). x is the dot centre's column, y its row; interval: a third of the dot radius + 1 px +
the calibration misfit.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)


def axes(image):
    ink = L.ink_of(image)
    A = L.calibrate(ink, xlab=[(1016, 800), (1812, 1600), (2608, 2400), (3398, 3200)],
                    ylab=[(92, 60), (980, 40), (1860, 20)], tick_min=25)
    return ink, A


def read(image, at):
    ink, A = axes(image)
    pts, rmax = L.filled_blobs(ink, A, core_frac=0.6)
    out = []
    for c, r, v in sorted(pts):
        y = A.y(r)
        d = abs(A.by) * (rmax / 3 + 1 + A.my)
        out.append({"x": A.x(c), "y": y, "lo": y - d, "hi": y + d, "px": [c, r],
                    "px_lo": r + rmax / 3 + 1, "px_hi": r - rmax / 3 - 1,
                    "note": f"dot centre; dot radius {rmax:.1f} px; misfit x {A.mx:.2f} px, y {A.my:.2f} px"})
    return out
