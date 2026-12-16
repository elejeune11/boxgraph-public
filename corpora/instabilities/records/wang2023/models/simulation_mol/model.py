# Method of lines for Eqs. (10)-(15) as the paper discretizes them (Eqs. 17-18):
#   dw_i/dt = -(1/eta) [ B D4 w - h <eps> D2 w + K w ]_i
#   d<eps>/dt = -V - dx sum_{i=1}^{N-1} (D2 w)_i dw_i/dt
# N nodes on [0, 1], dx = 1/(N-1), clamped ends w = dw/dx = 0 (ghost nodes mirrored),
# second-order central differences; initial w_i uniform in [-w0, w0] (seeded), <eps>(0) = 0.
# Integrated with a stiff BDF solver (the paper used MATLAB ode15s).
# p = -h <eps> (Eq. 11). t_c = time of the maximum of p; lambda = 1/n with n the number of
# peaks of the profile (Section 3).
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import diags


def bending(h, nu):
    return h ** 3 / (12.0 * (1.0 - nu ** 2))


def operators(N):
    dx = 1.0 / (N - 1)
    n = N - 2  # interior unknowns, nodes 2..N-1
    D2 = diags([np.ones(n - 1), -2 * np.ones(n), np.ones(n - 1)], [-1, 0, 1]).toarray() / dx ** 2
    D4 = diags([np.ones(n - 2), -4 * np.ones(n - 1), 6 * np.ones(n), -4 * np.ones(n - 1), np.ones(n - 2)],
               [-2, -1, 0, 1, 2]).toarray()
    # clamped: w_1 = 0 and ghost w_0 = w_2 (zero slope), likewise at the right end
    D4[0, 0] += 1.0
    D4[-1, -1] += 1.0
    return dx, D2, D4 / dx ** 4


def count_peaks(w, frac):
    """Interior local maxima of the full profile above frac * max|w|."""
    full = np.concatenate([[0.0], w, [0.0]])
    a = np.max(np.abs(full))
    if a == 0:
        return 0
    c = full[1:-1]
    m = (c > full[:-2]) & (c >= full[2:]) & (c > frac * a)
    return int(np.sum(m))


def simulate(inputs, settings, t_eval=None):
    h, nu, K, eta, V, w0 = (inputs[k] for k in ("h", "nu", "K", "eta", "V", "w0"))
    N = int(settings.get("N", 128))
    seed = int(settings.get("seed", 0))
    rtol = float(settings.get("rtol", 1e-6))
    B = bending(h, nu)
    dx, D2, D4 = operators(N)
    rng = np.random.default_rng(seed)
    w_init = rng.uniform(-w0, w0, N)[1:-1]  # end nodes are held at zero by the boundary condition
    A = -(B * D4 + K * np.eye(N - 2)) / eta
    n = N - 2

    def rhs(t, y):
        w, eps = y[:n], y[n]
        dw = A @ w + (h * eps / eta) * (D2 @ w)
        deps = -V - dx * np.dot(D2 @ w, dw)
        return np.concatenate([dw, [deps]])

    def jac(t, y):
        w, eps = y[:n], y[n]
        J = np.zeros((n + 1, n + 1))
        Jw = A + (h * eps / eta) * D2
        J[:n, :n] = Jw
        J[:n, n] = (h / eta) * (D2 @ w)
        d2w = D2 @ w
        dw = Jw @ w
        J[n, :n] = -dx * (D2.T @ dw + Jw.T @ d2w)
        J[n, n] = -dx * np.dot(d2w, J[:n, n])
        return J

    t_end = float(inputs["ua"]) / V
    y0 = np.concatenate([w_init, [0.0]])
    atol = np.concatenate([np.full(n, w0 * float(settings.get("atol_rel", 1e-280))), [1e-14]])
    sol = solve_ivp(rhs, (0.0, t_end), y0, method="BDF", jac=jac, rtol=rtol, atol=atol,
                    t_eval=t_eval, dense_output=t_eval is None)
    return sol, h


def run(inputs, settings):
    frac = float(settings.get("peak_fraction", 0.0))
    n_out = int(settings.get("n_out", 4000))
    sol, h = simulate(inputs, settings)
    t = np.linspace(0.0, sol.t[-1], n_out + 1)
    Y = sol.sol(t)
    p = -h * Y[-1]
    i = int(np.argmax(p))
    if i >= len(t) - 2:
        # p still rising when compression ends: the sheet has not wrinkled by t_a
        return {"tc": None, "pc": None, "lam_c": None}
    tc, pc = float(t[i]), float(p[i])
    if 0 < i < len(t) - 1:
        y0_, y1_, y2_ = p[i - 1], p[i], p[i + 1]
        den = y0_ - 2 * y1_ + y2_
        if den < 0:
            d = max(-1.0, min(1.0, 0.5 * (y0_ - y2_) / den))
            tc = float(t[i] + d * (t[1] - t[0]))
            pc = float(y1_ - 0.25 * (y0_ - y2_) * d)
    npk = count_peaks(sol.sol(tc)[:-1], frac)
    lam_c = 1.0 / npk if npk > 0 else None
    return {"tc": tc, "pc": pc, "lam_c": lam_c}
