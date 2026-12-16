"""Fig. 5a (PDF p. 10): V,N phase plane of the all-K+ system, solid lines: the V-dot = 0 nullclines for
I = 0, 25, 100 and 400 (labelled on the curves) and the N-dot = 0 nullcline N_inf(V) (the rising
sigmoid); the dashed line is a trajectory (not read).

Calibration (_meas.calibrate): the frame's left side is the N axis, with ticks every 0.2 right of
it (labels 1, 0.8, ..., 0); the frame's bottom side is the V axis at the left end labelled -50, with
ticks every 10 mV above it. The bottom side is one tick spacing below the tick labelled 0, i.e.
N = -0.2 (unlabelled; the fit through the labelled ticks checks it).

Each curve is read in segments between the places where it crosses another curve or the dashed
trajectory; in each segment it is followed with _lib.track from a seed (the segment's first column
and a rough N that picks the curve there), through the solid ink. A column is read only where one
run overlaps the followed line and the run is no taller than the line's slope explains (no other
curve or the dashed trajectory touching it); crossings are therefore left out by the code itself.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_meas.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
L = _m.L


def _cal(image, xticks, yticks, yside="both", xside="both", tick_len=None):
    return _m.calibrate(image, xticks, yticks, yside, xside, tick_len, fill=0.5, tick_min=16)


L.calibrate = _cal  # this module's private copy of _lib reads with the Fig. 4 tick options

X_TICKS = (-50.0, 10.0)
Y_TICKS = (-0.2, 0.2)


def read_curve(image, at, segments):
    """segments: [(v_from, v_to, seed_n)]: the curve is followed from a seed at v_from (the run
    nearest seed_n) and read only for v_from <= V <= v_to, so the tracker never has to choose a
    branch at a crossing. Positions outside every segment are not read."""
    out = []
    for x in at:
        xv = float(x)
        seg = next((s for s in segments if s[0] <= xv <= s[1]), None)
        if seg is None:
            out.append({"x": xv, "y": None, "note": "between segments (a crossing)"})
            continue
        r = L.read_tracked(image, [x], X_TICKS, Y_TICKS, seg[2], yside="right", xside="above",
                           c_from_value=seg[0])[0]
        out.append(r)
    return out
