"""Fig. 10 (p. 13), main panel: the open circles of ionic current density (-C_M dV/dt, 0.29 ms after a
short shock) against displacement V, axon 17, 6.3 degC. Rendered at 900 dpi.

Calibration with the shared oblique-axis code in _fig13.py: x ticks every 10 mV (labels -100, -50,
+50 on the 1st, 6th and 15th ticks from the origin... matched: -100 sits on tick -10, -50 on tick -5,
+50 on tick +5); y ticks every 100 uA/cm2, labels +100 ... +500 on the five ticks above the abscissa.
The two ticks below the abscissa are labelled '-200' (upper) and '-100' (lower) on the page, the
inverse of their order (question q_fig10_axis); they are equally spaced with the upper ticks, so the
lattice of all ticks is used and they count as -100 and -200. Only the upper five labels were
matched.

Points: open circles found as the white holes their rings enclose (area 300-600 px, sides 18-28 px,
nearly square). Digit holes (the 0s of the labels) are 42 px tall and are excluded by size. Circles
whose hole is cut by the abscissa or by a neighbouring circle are not found; the inset
(fig10_inset_points) reads the region of the origin tenfold. The inset (right of the main ordinate,
above row 1150) is excluded here.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig13", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig13.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

MAIN_BOX = (0, 300, 2160, 1860)
INSET_BOX = (1250, 300, 1900, 1150)


def circles(dark, inside):
    return [q for q in _f.open_circles(dark, inside, min_area=300, max_side=28) if min(q[3], q[4]) >= 18]


def read(image, at):
    cal = _f.calibrate(image, y_step=100.0, x_step=10.0, box=MAIN_BOX, extra=4)

    def inside(c, r):
        if INSET_BOX[0] - 40 <= c and r <= INSET_BOX[3]:
            return False
        return r <= 1800

    return _f.readings(cal, circles(cal["dark"], inside), "open circle (main panel)")
