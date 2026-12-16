# Straight-line fit of ln(y) against t for t >= t_min (ms): tau = -1/slope.
import numpy as np


def _tau(curve, t_min):
    x = np.asarray(curve["x"], float)
    y = np.asarray(curve["y"], float)
    k = x >= t_min
    slope, _ = np.polyfit(x[k], np.log(y[k]), 1)
    return float(-1.0 / slope)


def run(inputs, settings):
    t = float(settings.get("t_min", 1.0))
    return {"tau_h": _tau(inputs["INa"], t), "tau_offon": _tau(inputs["excess"], t)}
