# Ratio of the charge moved between V_lo and V_hi (mV) on two Q-V curves; linear interpolation.
import numpy as np


def _at(curve, v):
    x = np.asarray(curve["x"], float)
    y = np.asarray(curve["y"], float)
    o = np.argsort(x)
    return float(np.interp(v, x[o], y[o]))


def run(inputs, settings):
    lo, hi = float(settings.get("V_lo", -70)), float(settings.get("V_hi", 20))
    r = (_at(inputs["I"], hi) - _at(inputs["I"], lo)) / (_at(inputs["Q_on"], hi) - _at(inputs["Q_on"], lo))
    return {"ratio": r, "immobilized": 1.0 - r}
