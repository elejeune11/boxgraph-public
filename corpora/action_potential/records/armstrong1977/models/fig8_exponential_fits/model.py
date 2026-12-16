# Least-squares fit of a single exponential with offset, Q(t) = a + b exp(-t/tau), to each curve.
import numpy as np
from scipy.optimize import curve_fit


def _tau(curve):
    x = np.asarray(curve["x"], float)
    y = np.asarray(curve["y"], float)

    def f(t, a, b, tau):
        return a + b * np.exp(-t / tau)

    p0 = (y[np.argmax(x)], y[np.argmin(x)] - y[np.argmax(x)], (x.max() - x.min()) / 4.0)
    p, _ = curve_fit(f, x, y, p0=p0, maxfev=20000)
    return float(p[2])


def run(inputs, settings):
    return {"tau_slow": _tau(inputs["Q_slow"]), "tau_fast": _tau(inputs["Q_fast"])}
