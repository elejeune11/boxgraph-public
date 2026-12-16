# A single exponential declining to zero, I = I1 exp(-(t - t1)/tau), fitted by unweighted least
# squares to the points of the tail with t <= t_last (t1 is the first point's time; I1 and tau
# are free). Starting values: the log-linear fit of the positive points.
import math


def run(inputs, settings):
    import numpy as np
    from scipy.optimize import curve_fit

    pts = sorted((x, y) for x, y in zip(inputs["I"]["x"], inputs["I"]["y"]) if x <= settings["t_last"])
    t = np.array([p[0] for p in pts], float)
    i = np.array([p[1] for p in pts], float)
    t1 = t[0]
    pos = i > 0
    a, b = np.polyfit(t[pos] - t1, np.log(i[pos]), 1)
    p0 = (math.exp(b), -1.0 / a)
    (i1, tau), _ = curve_fit(lambda x, i1, tau: i1 * np.exp(-(x - t1) / tau), t, i, p0=p0, maxfev=10000)
    return {"tau": float(tau)}
