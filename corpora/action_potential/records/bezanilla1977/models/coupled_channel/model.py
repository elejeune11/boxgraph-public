# Linear six-state scheme x4 - x3 - x2 - x1 - x1z - h2 at constant potential, solved exactly
# with the matrix exponential. Rates in 1/ms, time in ms, currents in mA/cm2.
import numpy as np
from scipy.linalg import expm


def rate_matrix(inputs):
    """dX/dt = A X for X = (x4, x3, x2, x1, x1z, h2)."""
    forward = [inputs["a"], inputs["a"], inputs["a"], inputs["kappa"], inputs["eps"]]
    backward = [inputs["b"], inputs["b"], inputs["b"], inputs["lam"], inputs["pi_h"]]
    A = np.zeros((6, 6))
    for i, (f, g) in enumerate(zip(forward, backward)):
        A[i + 1, i] += f
        A[i, i] -= f
        A[i, i + 1] += g
        A[i + 1, i + 1] -= g
    return A


def start(inputs):
    return np.array([inputs["x4_0"], 1.0 - inputs["x4_0"], 0.0, 0.0, 0.0, 0.0])


def states(inputs, t):
    return expm(rate_matrix(inputs) * t) @ start(inputs)


def course(inputs, t_end, dt):
    """Times and states (rows) every dt from 0 to t_end, by repeated exact steps."""
    n = int(round(t_end / dt))
    step = expm(rate_matrix(inputs) * dt)
    x = start(inputs)
    out = [x]
    for _ in range(n):
        x = step @ x
        out.append(x)
    return np.arange(n + 1) * dt, np.array(out)


def run(inputs, settings):
    x = states(inputs, inputs["t"])
    return {"I": float(x[3] * inputs["Ibar"]), "x1": float(x[3]), "x1z": float(x[4]), "h2": float(x[5])}
