"""Fig. 3a (PDF p. 6): measured voltage records of one fibre, all-Ca++ conditions (high-Ca++ ASW,
Cs/TEA/EGTA perfusate), stimuli 60 uA/cm^2 (lower trace) and 240 uA/cm^2 (upper trace) by the
caption. Axes: V in mV, ticks every 10 mV right of the axis line (labels 30 ... -30); time in ms,
ticks every 25 ms on both sides of the axis (labels 0, 50, ..., 200). The x axis is at V = -30, the
y axis at t = 0 (both labelled). See _meas.py and _lib.py for the method.

The two traces cross once, at about 225 ms (the 240 trace falls after the stimulus ends, the 60
trace is still rising). A column is read only where it holds exactly two runs of curve ink; the
240 trace is the upper run before the crossing and the lower run after it. Which side of the
crossing a column is on is found from the image: the first column (left to right, past the 240
trace's rise) where the column holds a single run, the two lines touching."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_meas.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)
L = _k.L

X_TICKS = (0.0, 25.0)
Y_TICKS = (-30.0, 10.0)
YSIDE = "right"
XSIDE = "both"


def _crossing_value(image):
    cal = _k.calibrate(image, X_TICKS, Y_TICKS, YSIDE, XSIDE)
    solid, _ = L.curve_masks(cal)
    c0, r0, c1, r1 = cal["box"]
    # scan from the right half of the box leftwards from its end; the crossing is the right-most
    # column with a single run that lies between two-run columns
    two = [len(L.col_runs(solid, c)) == 2 for c in range(c0, c1)]
    mid = (c0 + c1) // 2
    for c in range(c1 - 1 - int(0.02 * (c1 - c0)), mid, -1):
        if not two[c - c0]:
            return cal["xi"] + cal["xs"] * c
    return None


def read_trace(image, at, upper_before):
    """upper_before: True for the trace that is the upper one before the crossing (240)."""
    xc = _crossing_value(image)
    out = []
    for x in at:
        before = xc is None or float(x) < xc
        pick = 0 if (before == upper_before) else 1
        r = L.read_runs(image, [x], X_TICKS, Y_TICKS, pick=pick, n=2, yside=YSIDE, xside=XSIDE)[0]
        if r.get("note") and xc is not None:
            r["note"] = r["note"] + f"; crossing read at {xc:.1f} ms"
        out.append(r)
    return out
