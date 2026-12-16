# One shooting trajectory of Eq. (25) at a given beta, as drawn in Figs. 13 and 14.
#   beta xi''' - xi'' - mu (1 - xi + eps xi^2) xi' - xi = 0                     (25)
#   xi(0) = Delta, xi'(0) = lambda0 Delta, xi''(0) = lambda0^2 Delta              (29)
# lambda0 the positive root of beta lambda^3 - lambda^2 - mu lambda - 1 = 0 (28).
# Returns xi on a regular grid of tau from 0, until |xi| passes `cap` (the trajectory has escaped,
# beyond what the figures draw). Delta is not printed: a different Delta moves the early,
# exponential part of the trajectory along tau by ln(Delta'/Delta)/lambda0, which the comparisons
# absorb by a bounded shift along tau.
import numpy as np
from scipy.integrate import solve_ivp


def _lambda0(beta, mu):
    roots = np.roots([beta, -1.0, -mu, -1.0])
    return max(r.real for r in roots if abs(r.imag) < 1e-9 and r.real > 0)


def run(inputs, settings):
    mu, eps, beta = float(inputs["mu"]), float(inputs["eps"]), float(inputs["beta"])
    lam = _lambda0(beta, mu)
    d = settings["delta"]

    def rhs(t, y):
        x, xp, xpp = y
        return [xp, xpp, (xpp + mu * (1.0 - x + eps * x * x) * xp + x) / beta]

    def out(t, y):
        return abs(y[0]) - settings["cap"]

    out.terminal = True
    taus = np.arange(0.0, settings["tau_end"] + 1e-9, settings["dtau"])
    sol = solve_ivp(rhs, [0.0, float(taus[-1])], [d, lam * d, lam * lam * d], method="LSODA",
                    rtol=settings["rtol"], atol=settings["rtol"] * 1e-2, events=[out], dense_output=True)
    keep = taus[taus <= sol.t[-1]]
    xs = sol.sol(keep)[0]
    return {"xi": {"x": [round(float(t), 10) for t in keep], "y": [float(v) for v in xs]}}
