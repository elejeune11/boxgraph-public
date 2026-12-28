# I(t) = A exp(-t/tau) + C by least squares on the points read from a trace between t_start and t_end: for each tau
# the best A and C follow linearly, and tau is found on a grid refined around its best value.
# The result is given at the points of Fig. 5 taken with the same pulse: those within `tolerance` of V + V_shift.
import numpy as np


def fit_tau(x, y, t_start, t_end):
    x, y = np.array(x, float), np.array(y, float)
    k = (x >= t_start - 1e-9) & (x <= t_end + 1e-9)
    x, y = x[k], y[k]

    def sse(tau):
        M = np.column_stack([np.exp(-(x - x[0]) / tau), np.ones(len(x))])
        r = M @ np.linalg.lstsq(M, y, rcond=None)[0] - y
        return float(r @ r)

    span = x[-1] - x[0]
    g = np.geomspace(0.01 * span, 10.0 * span, 200)
    for _ in range(5):
        i = int(np.argmin([sse(q) for q in g]))
        g = np.geomspace(g[max(i - 1, 0)], g[min(i + 1, len(g) - 1)], 41)
    return float(g[len(g) // 2])


def at_points(at, V, tau, tolerance):
    x = list(at["x"])
    return {"x": x, "y": [tau if abs(v - V) <= tolerance else None for v in x]}


def run(inputs, settings):
    tau = fit_tau(inputs["I"]["x"], inputs["I"]["y"], settings["t_start"], settings["t_end"])
    return {"tau": at_points(inputs["at"], inputs["V"] + settings["V_shift"], tau, settings["tolerance"])}
