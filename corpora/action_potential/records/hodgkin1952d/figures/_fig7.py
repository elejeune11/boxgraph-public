"""Fig. 7 (p. 16): alpha_m (open markers) and beta_m (filled markers) against V at 6 degC, with
the smooth curves of eqns. (20) and (21). x ticks -110 ... +10 mV point up from the x axis; y
ticks 0 ... 10 msec^-1 (with half-unit minor ticks, shorter) point right from the left axis, 0 on
the x axis line. The legend block and the curve labels alpha_m, beta_m are excluded by boxes found
by eye on the rendered crop. The point on the vertical line at V = 0 is the beta_m of axon 41
(half-filled in the legend; it reads as open). See _g.py and _hh.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_g", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_g.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)

SPEC = dict(
    XL=[-110, -100, -90, -80, -70, -60, -50, -40, -30, -20, -10, 0, 10],
    # labels 0, 1, ..., 10; the unlabelled minor ticks between them are as long as the labelled
    # ones and are matched as the halves, so the match cannot slip by half a unit
    YL=[k / 2 for k in range(21)],
    cal=dict(x_side="above", y_side="right", tick=(20, 90), y_zero_on_axis=True),
    exclude=[(1490, 0, 2080, 830),     # legend
             (715, 800, 860, 910),      # label alpha_m
             (2270, 1575, 2400, 1690),  # label beta_m
             # a 20-row cut in the vertical line at V = 0 (no marker there): the line and the two
             # curves enclose a triangle that hole filling would otherwise turn into one blob
             (2440, 1595, 2490, 1615)],
    # bottom edge 12 px above the axis band: the thick axis otherwise closes the region under the
    # crossing curves, which hole filling turns into one large blob
    box=(300, 0, 2773, 1972),
    markers=dict(radius=9, min_area=600, open_max=0.9),
)
# for the curves: no bottom cut (beta_m runs within a few pixels of the axis for V < -50 mV)
CSPEC = dict(SPEC, box=None)


def points(image, kind):
    """kind 'alpha': open markers left of the vertical line at V = 0; 'beta': filled markers and
    the marker on the line at V = 0 (axon 41). A merged blob with mostly solid ink (an open and a
    filled marker overlapping where the curves cross) is left out of both."""
    cal, mask, blobs, lab = G.setup(image, SPEC)
    v0 = cal.x.to_pixel(0.0)
    tol = 2 * (cal.x.to_pixel(10.0) - v0) / 10  # 2 mV in pixels
    out = []
    for b in blobs:
        if b["merged"] and 0.84 < b["inkfrac"] < 0.97:
            continue
        on_line = abs(b["col"] - v0) < tol
        if kind == "alpha" and b["open"] and not on_line:
            out += G.H.point_readings(cal, [b])
        elif kind == "beta" and (not b["open"] or on_line):
            out += G.H.point_readings(cal, [b], note="on the line at V = 0: axon 41" if on_line else "")
    return sorted(out, key=lambda r: r["x"])
