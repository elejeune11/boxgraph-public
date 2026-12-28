# fit_tail_time_constant applied to a tail of Fig. 1: inward current from the zero of the axis, time from the first
# position read, over window_ms.
import importlib.util
import math
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fit_tail_time_constant", "model.py")
_s = importlib.util.spec_from_file_location("fit_tail_time_constant_model", _p)
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def run(inputs, settings):
    pts = sorted(zip(inputs["I"]["x"], inputs["I"]["y"]))
    pts = [(t - pts[0][0], -i) for t, i in pts if t - pts[0][0] <= settings["window_ms"] + 1e-9 and i < 0]
    return _m.run({"lnI": {"x": [t for t, _ in pts], "y": [math.log(i) for _, i in pts]}}, settings)
