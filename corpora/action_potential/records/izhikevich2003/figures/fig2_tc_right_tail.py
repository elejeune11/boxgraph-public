"""Fig. 2, right TC panel: v at given times after the current returns to the dashed line, after the
rebound burst. y from the "-87 mV" baseline and the 20 mV bar; x from the 40 ms bar and the step's
riser. The interval adds the effect of the time scale's uncertainty (the column read) on v."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_tc", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tc.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
TC = _m.TC


def read(image, at):
    T = TC(image)
    c, w = T.step_col("right")
    out = []
    for t in at:
        cols = [c + t * T.ms[k] for k in ("mid", "short", "long")]
        rows = [T.trace_row(cc, "right") for cc in cols]
        if any(r is None for r in rows):
            out.append({"x": t, "y": None, "note": "no trace at this column"})
            continue
        y, lo, hi = T.volts(rows[0], "right", -87, T.lw / 2)
        ys = [T.volts(r, "right", -87, 0)[0] for r in rows]
        lo -= y - min(ys)
        hi += max(ys) - y
        out.append({"x": t, "y": y, "lo": lo, "hi": hi, "px": [cols[0], rows[0]]})
    return out
