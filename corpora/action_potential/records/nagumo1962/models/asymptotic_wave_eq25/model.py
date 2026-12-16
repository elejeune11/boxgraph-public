# Asymptotic waveform of the distributed BVP line, Eqs. (25)-(29), found by shooting on beta.
#   beta xi''' - xi'' - mu (1 - xi + eps xi^2) xi' - xi = 0          (25)
#   beta = theta^-2                                                   (26)
#   H(lambda) = beta lambda^3 - lambda^2 - mu lambda - 1 = 0          (28), lambda0 its positive root
#   xi(0) = Delta, xi'(0) = lambda0 Delta, xi''(0) = lambda0^2 Delta  (29)
# A trajectory leaves the neighbourhood of xi = 0 upward or downward; the sought beta is where the
# direction of escape changes (Fig. 12). Bisection on beta inside the bracket [beta_lo, beta_hi].
import numpy as np
from scipy.integrate import solve_ivp


def _lambda0(beta, mu):
    roots = np.roots([beta, -1.0, -mu, -1.0])
    return max(r.real for r in roots if abs(r.imag) < 1e-9 and r.real > 0)


def _fate(beta, mu, eps, s):
    lam = _lambda0(beta, mu)
    d = s["delta"]

    def rhs(t, y):
        x, xp, xpp = y
        return [xp, xpp, (xpp + mu * (1.0 - x + eps * x * x) * xp + x) / beta]

    def up(t, y):
        return y[0] - s["escape_up"]

    def down(t, y):
        return y[0] + s["escape_down"]

    up.terminal = True
    down.terminal = True
    sol = solve_ivp(rhs, [0.0, s["tau_max"]], [d, lam * d, lam * lam * d], method="LSODA",
                    rtol=s["rtol"], atol=s["rtol"] * 1e-2, events=[up, down])
    if sol.t_events[0].size:
        return 1, sol
    if sol.t_events[1].size:
        return -1, sol
    return 0, sol


def run(inputs, settings):
    mu, eps = inputs["mu"], inputs["eps"]
    lo, hi = settings["beta_lo"], settings["beta_hi"]
    f_lo = _fate(lo, mu, eps, settings)[0]
    f_hi = _fate(hi, mu, eps, settings)[0]
    if f_lo == f_hi or 0 in (f_lo, f_hi):
        return {"beta": float("nan"), "theta": float("nan")}
    for _ in range(settings["n_bisect"]):
        mid = 0.5 * (lo + hi)
        if _fate(mid, mu, eps, settings)[0] == f_lo:
            lo = mid
        else:
            hi = mid
    beta = 0.5 * (lo + hi)
    return {"beta": beta, "theta": beta ** -0.5}
