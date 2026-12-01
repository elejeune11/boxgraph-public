import math

import numpy as np
from scipy.optimize import minimize_scalar


def run(inputs, settings):
    Nt, g = inputs["Nt"], inputs["gamma"]
    pc, ps = inputs["phi_c"], inputs["phi_s"]
    pm = 0.5 * (ps + pc)
    a = math.exp(0.5 * (ps - pc))
    Nmax = Nt * a * g / (a * g + 2.0)
    Phi_max = Nmax * pm                                     # Eq. 9

    # Phi(N) on both branches of Eq. 8 for N <= Nmax; Phi_crit is the largest force at which a
    # root exists, the fold d Phi/dN = 0 (on the plus, unstable, branch)
    def phi_plus(N):
        return N * pm + N * math.acosh(max(a * g * (Nt - N) / (2.0 * N), 1.0))

    n = int(settings.get("grid", 200001))
    Ns = np.linspace(Nmax * 1e-3, Nmax, n)
    vals = np.array([phi_plus(x) for x in Ns])
    i = int(np.argmax(vals))
    lo, hi = Ns[max(i - 1, 0)], Ns[min(i + 1, n - 1)]
    res = minimize_scalar(lambda N: -phi_plus(N), bounds=(lo, hi), method="bounded",
                          options={"xatol": 1e-10 * Nt})
    Phi_crit = max(-res.fun, vals[i])
    return {"Nmax": Nmax, "Phi_max": Phi_max, "Phi_crit": Phi_crit,
            "error_of_crit": 100.0 * (Phi_crit - Phi_max) / Phi_crit,
            "error_of_max": 100.0 * (Phi_crit - Phi_max) / Phi_max}
