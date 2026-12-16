"""Fig. 6b (page 9): explained variance of spike times against the time window, the red curve (the
pyramidal Nr5a1 example cell). Calibration by the tick marks (_fi.calibrate_ticks: x ticks 0, 5, 10,
15, 20; y ticks 1, 0.75, 0.5, 0.25 and the axis line as 0). In each requested column the red pixels
(r > 140, g, b < 90) form one run; the value is its centre, the interval its extent plus the misfit."""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_fi", Path(__file__).with_name("_fi.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    cal = F.calibrate_ticks(image, ["0", "5", "10", "15", "20"], ["1", "0.75", "0.5", "0.25", "0"])
    rgb = image[..., :3].astype(int)
    red = (rgb[..., 0] > 140) & (rgb[..., 1] < 90) & (rgb[..., 2] < 90)
    out = []
    for a in at:
        x = float(a)
        col = int(round((x - cal["fx"][1]) / cal["fx"][0]))
        rr = F.runs(red[:, col])
        if not rr:
            out.append({"x": x, "y": None, "note": f"no red in column {col}"})
            continue
        s, e = max(rr, key=lambda t: t[1] - t[0])
        y = float(np.polyval(cal["fy"], (s + e) / 2.0))
        lo = float(np.polyval(cal["fy"], e)) - cal["ymis"]
        hi = float(np.polyval(cal["fy"], s)) + cal["ymis"]
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [col, (s + e) / 2.0], "px_lo": s, "px_hi": e,
                    "note": f"red run rows {s}-{e}; misfit x {cal['xmis']:.3f} ms, y {cal['ymis']:.4f}"})
    return out
