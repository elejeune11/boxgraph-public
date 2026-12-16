# The boundary-value problem (23) on the distributed line, with the input F(t) of Eq. (24):
#   d3z/dt dx2 = d2z/dt2 + mu (1 - z + eps z^2) dz/dt + z,   x >= 0, t >= 0
#   z = dz/dt = 0 on t = 0;  z = F(t) on x = 0.
# With v = dz/dt the equation is  v_xx = v_t + mu (1 - z + eps z^2) v + z,  i.e. the parabolic system
#   v_t = v_xx - mu (1 - z + eps z^2) v - z,   z_t = v,
# with v = F'(t) at x = 0 and v = z = 0 at t = 0. It is solved by the method of lines: second-order
# central differences in x on a grid of step dx, a stiff adaptive integrator (BDF) in t. The line is
# x >= 0 in the paper; here it is cut at x = length with v = 0 there (z stays 0), an added choice
# refined in refinements.yaml. Returns z at the requested x (a grid point) and t.
import math

import numpy as np
from scipy import sparse
from scipy.integrate import solve_ivp


def _F(t, t0, z0):
    return 0.5 * z0 * (1.0 - math.cos(2.0 * math.pi * t / t0)) if 0.0 <= t <= t0 else 0.0


def _dF(t, t0, z0):
    return 0.5 * z0 * (2.0 * math.pi / t0) * math.sin(2.0 * math.pi * t / t0) if 0.0 <= t <= t0 else 0.0


def run(inputs, settings):
    mu, eps = float(inputs["mu"]), float(inputs["eps"])
    t0, z0 = float(inputs["t0"]), float(inputs["z0"])
    x, t = float(inputs["x"]), float(inputs["t"])
    if x <= 0.0:
        return {"z": _F(t, t0, z0)}
    if t <= 0.0:
        return {"z": 0.0}
    dx, length = float(settings["dx"]), float(settings["length"])
    n = int(round(length / dx)) - 1  # interior points x_i = i dx, i = 1..n; v = 0 at x = length
    k = int(round(x / dx))
    if abs(k * dx - x) > 1e-9 or not 1 <= k <= n:
        raise ValueError(f"x = {x} is not an interior grid point for dx = {dx}, length = {length}")
    lap = sparse.diags([np.ones(n - 1), -2.0 * np.ones(n), np.ones(n - 1)], [-1, 0, 1], format="csr") / dx ** 2
    eye = sparse.identity(n, format="csr")

    def rhs(tt, y):
        v, z = y[:n], y[n:]
        dv = lap @ v - mu * (1.0 - z + eps * z * z) * v - z
        dv[0] += _dF(tt, t0, z0) / dx ** 2
        return np.concatenate([dv, v])

    def jac(tt, y):
        v, z = y[:n], y[n:]
        a = lap - sparse.diags(mu * (1.0 - z + eps * z * z))
        b = sparse.diags(-mu * (-1.0 + 2.0 * eps * z) * v - 1.0)
        return sparse.bmat([[a, b], [eye, None]], format="csc")

    sol = solve_ivp(rhs, [0.0, t], np.zeros(2 * n), method="BDF", jac=jac, rtol=float(settings["rtol"]),
                    atol=float(settings["rtol"]) * 1e-2, max_step=float(settings["max_step"]))
    if not sol.success:
        raise RuntimeError(sol.message)
    return {"z": float(sol.y[n + k - 1, -1])}
