# Bi-clamped rod: the six first-order equations (1.1)-(1.7) with boundary conditions (2.1) and (2.4),
# solved as a two-point boundary value problem at a given temperature parameter Delta t (the abscissa
# of Figs. 5a-d). The paper uses a Mathcad shooting method with Runge-Kutta; here scipy's collocation
# solver solve_bvp, as in biclamped_shooting. Delta t is the input; p and the deformed length l* are
# the unknown parameters, fixed by x(l*) = 1, theta(l*) = 0 and s(l*) = 1.
# Integration variable tau = s*/l* in [0, 1].
import numpy as np
from scipy.integrate import solve_bvp


def run(inputs, settings):
    lam, dt = inputs["lam"], inputs["dt"]
    n = int(settings["n_nodes"])
    tol = float(settings["tol"])
    if dt <= 4 * np.pi**2:
        raise ValueError("Delta t below the critical value 4 pi^2: the rod is straight")

    def f(t, z, par):
        x, y, th, ka, s = z
        p, L = par
        eps = dt / lam**2 - p / lam**2 * np.cos(th)          # Eq. 1.7
        return np.vstack([L * np.cos(th),                     # Eq. 1.1
                          L * np.sin(th),                     # Eq. 1.2
                          L * ka,                             # Eq. 1.3
                          -L * p * np.sin(th),                # Eq. 1.5 (Eq. 1.6: p constant)
                          L / (1.0 + eps)])                   # Eq. 1.4

    def bc(za, zb, par):
        return np.array([za[0], za[1], za[2], za[4],          # x(0) = y(0) = theta(0) = 0, s(0) = 0
                         zb[0] - 1.0, zb[2], zb[4] - 1.0])    # x(l*) = 1, theta(l*) = 0, s(l*) = 1

    # starting guess: the first clamped mode with the length excess of the linear theory,
    # l* - 1 ~ (Delta t - 4 pi^2)/lambda^2, y = A (1 - cos 2 pi tau), l* - 1 ~ (pi A)^2
    L0 = 1.0 + (dt - 4 * np.pi**2) / lam**2
    t = np.linspace(0.0, 1.0, n)
    A = np.sqrt(L0 - 1.0) / np.pi
    th = A * 2 * np.pi * np.sin(2 * np.pi * t)
    z0 = np.vstack([t, A * (1 - np.cos(2 * np.pi * t)), th,
                    A * 4 * np.pi**2 * np.cos(2 * np.pi * t), t])
    sol = solve_bvp(f, bc, t, z0, p=[4 * np.pi**2, L0], tol=tol, max_nodes=200000)
    if not sol.success:
        raise RuntimeError("solve_bvp did not converge: " + sol.message)
    p, L = sol.p
    tt = np.linspace(0.0, 1.0, 20001)
    z = sol.sol(tt)
    y, th, ka = z[1], z[2], z[3]
    i = int(np.argmax(np.abs(y)))
    sign = np.sign(y[i])                                       # report the upward-buckled branch
    if np.max(np.abs(y)) < 1e-6:
        raise RuntimeError("converged to the straight solution")
    return {"p": float(p), "strain": float(L - 1.0), "ymax": float(abs(y[i])),
            "theta_max": float(np.max(np.abs(th))),
            "kappa_max": float(sign * ka[i])}
