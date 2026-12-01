"""2D persistent random walk in a persistence gradient, as described on p. 2 (Simulation setup).

Units: tau in h, g in h/mm, speeds in um/h, t in h; positions in um.
Only x matters for the averages: tau_p and v_c depend on x alone, and DI_y = 0 by symmetry.
"""
import math

import numpy as np


def _frac(x, W):
    """Position across the gradient region [-W, W], clipped to [0, 1]."""
    return np.clip((x + W) / (2.0 * W), 0.0, 1.0)


def run(inputs, settings):
    tmin, tmax, g = inputs["tau_min"], inputs["tau_max"], inputs["g"]
    vl, vr = inputs["vc_left"], inputs["vc_right"]
    T = inputs["t"]
    dt = float(settings["dt"])
    n = int(settings["n_samples"])
    rng = np.random.default_rng(int(settings["seed"]))
    W = (tmax - tmin) / (2.0 * g) * 1000.0  # mm -> um
    steps = int(round(T / dt))
    theta = rng.uniform(-math.pi, math.pi, n)  # random initial direction theta_0
    x = np.zeros(n)
    path = np.zeros(n)
    for k in range(steps):
        f = _frac(x, W)
        if k > 0:
            tau = tmin + (tmax - tmin) * f
            sd = np.sqrt(2.0 * dt / tau)
            d = rng.standard_normal(n) * sd
            bad = np.abs(d) >= math.pi  # -pi < delta theta < pi: redraw outside
            while bad.any():
                d[bad] = rng.standard_normal(int(bad.sum())) * sd[bad]
                bad = np.abs(d) >= math.pi
            theta = theta + d
        step = (vl + (vr - vl) * f) * dt
        x = x + step * np.cos(theta)
        path = path + step
    mx = float(x.mean())
    return {"mean_x": mx, "drift": mx / T, "DI_x": mx / float(path.mean())}
