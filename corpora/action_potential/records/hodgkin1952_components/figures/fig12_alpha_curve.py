"""Fig. 12, curve alpha as drawn, near where line A crosses it. From about 0 mV on, alpha
runs along the V axis and its ink merges with the axis line, so it is read as the centre of
the merged band with an interval covering the band. Two traces: one from alpha's rising
stretch near -19 mV (used up to +12 mV), one from the band near +30 mV (used from +14 mV),
because a trace carried through the crossing follows line A instead."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H


def read(image, at):
    fr, cal = F.setup(image)
    xs = [float(a) for a in at]
    left = [x for x in xs if x <= 12]
    right = [x for x in xs if x > 12]
    band = 0.5 * (cal["xband"][1] - cal["xband"][0] + 1)  # half the axis line's thickness
    out = H.trace_reading(cal, fr, (1174, 728), left, "curve alpha (merged with the V axis from about 0 mV)",
                          max_gap=24, extra_px=band + 2)
    c30 = H.to_px(cal, 30.0, 0.0)[0]
    rows = [m for m, w in H.runs_in_col(fr.dark, int(c30), cal["xband"][0] - 30, cal["xband"][1] + 30)]
    out += H.trace_reading(cal, fr, (c30, rows[0] + 0.5), right, "curve alpha on the V axis (merged band)",
                           max_gap=24, extra_px=band + 2)
    return H.finish(fr, out)
