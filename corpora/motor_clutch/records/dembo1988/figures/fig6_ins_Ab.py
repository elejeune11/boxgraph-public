"""Fig. 6 insert (p. 18): the filled triangles on the A_b hat curve (bond density of the few stretched bonds
of the catch-state) on the insert's expanded scale.

Calibration (see _lib.py): the insert's own axes; y ticks point right from its left side, labelled 0.0025,
0.0050, 0.0075; x ticks point up from its bottom, labelled 20 and 40. Only triangles are drawn in the insert,
so no shape test is needed: a triangle is a core of ink whose distance to white is at least 0.75 of the
largest in the insert (the curve, though thick at this resolution, is about half as thick as a triangle);
its value is the core's centre (a triangle's incentre). The curve label's bold A, whose core is as thick, is
left out by its place (a box around the label on the rendered crop). Interval: half the core's inscribed radius + 2 px +
the calibration misfit.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)


def read(image, at):
    ink = L.ink_of(image)
    A = L.calibrate(ink, xlab=[(880, 20), (1260, 40)], ylab=[(424, 0.0075), (862, 0.0050), (1300, 0.0025)])
    pts, rmax = L.filled_blobs(ink, A, core_frac=0.75)
    out = []
    for c, r, v in sorted(pts):
        if 1060 <= c <= 1220 and 850 <= r <= 1080:  # the curve's label "A_b" (bold A), not a symbol
            continue
        y = A.y(r)
        d = abs(A.by) * (0.5 * v + 2 + A.my)
        out.append({"x": float(A.x(c)), "y": float(y), "lo": float(y - d), "hi": float(y + d), "px": [c, r],
                    "px_lo": r + 0.5 * v + 2, "px_hi": r - 0.5 * v - 2,
                    "note": f"triangle core, inscribed radius {v:.1f} px; misfit x {A.mx:.2f} px, y {A.my:.2f} px"})
    return out
