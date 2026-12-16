# Deflected shape y(x) of the bi-clamped rod: Eqs. (1.1)-(1.7) with boundary conditions (2.1) and
# (2.4), solved as a two-point boundary value problem with scipy's solve_bvp exactly as in
# biclamped_shooting (deformed length l* = 1 + strain given; Delta t and p unknown), then y
# interpolated at the requested x along the solved centre line. The input curve supplies only the
# x positions at which y is wanted.
import numpy as np
from scipy.integrate import solve_bvp


def run(inputs, settings):
    lam = inputs["lam"]
    L = 1.0 + inputs["strain"]
    n = int(settings["n_nodes"])
    tol = float(settings["tol"])

    def f(t, z, par):
        x, y, th, ka, s = z
        p, dt = par
        eps = dt / lam**2 - p / lam**2 * np.cos(th)          # Eq. 1.7
        return np.vstack([L * np.cos(th), L * np.sin(th), L * ka, -L * p * np.sin(th), L / (1.0 + eps)])

    def bc(za, zb, par):
        return np.array([za[0], za[1], za[2], za[4], zb[0] - 1.0, zb[2], zb[4] - 1.0])

    t = np.linspace(0.0, 1.0, n)
    A = np.sqrt(max(L - 1.0, 1e-6)) / np.pi
    th = A * 2 * np.pi * np.sin(2 * np.pi * t)
    z0 = np.vstack([t, A * (1 - np.cos(2 * np.pi * t)), th, A * 4 * np.pi**2 * np.cos(2 * np.pi * t), t])
    p0 = 4 * np.pi**2
    sol = solve_bvp(f, bc, t, z0, p=[p0, p0 + lam**2 * (L - 1.0)], tol=tol, max_nodes=200000)
    if not sol.success:
        raise RuntimeError("solve_bvp did not converge: " + sol.message)
    tt = np.linspace(0.0, 1.0, 20001)
    z = sol.sol(tt)
    x, y = z[0], z[1]
    y = y * np.sign(y[len(y) // 2])                                # the upward-buckled branch
    xs = list(inputs["X"]["x"])
    return {"Y": {"x": xs, "y": [float(np.interp(v, x, y)) for v in xs]}}
