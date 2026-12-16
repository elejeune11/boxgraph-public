import math


def run(inputs, settings):
    """Match Eq. 6 (power p, delay t0, time constant tau) to Eq. 7 (power x, time
    constant tau_x) so that both reach I/I_inf = level at the same t with the same dI/dt."""
    x, p, L = inputs["x"], inputs["p"], inputs["level"]
    ux, up = L ** (1.0 / x), L ** (1.0 / p)  # 1 - exp(-s/tau) at the matching level
    # dI/dt = power * L * (1 - u) / (u * time constant): equal slopes give tau/tau_x
    tau_over_taux = (p * (1 - up) / up) / (x * (1 - ux) / ux)
    # equal times: tau_x * (-ln(1 - ux)) = tau * (-ln(1 - up)) - t0
    t0_over_tau = -math.log(1 - up) + math.log(1 - ux) / tau_over_taux
    # Eq. 3: t0 = tau ln[n_inf / (n_inf - n0)]
    n0_over_ninf = 1 - math.exp(-t0_over_tau)
    return {"t0_over_tau": t0_over_tau, "n0_over_ninf": n0_over_ninf, "tau_over_taux": tau_over_taux}


def symbolic():
    import sympy as sp
    x, p, level = sp.symbols("x p level", positive=True)
    ux, up = level ** (1 / x), level ** (1 / p)
    r = (p * (1 - up) / up) / (x * (1 - ux) / ux)
    t0 = -sp.log(1 - up) + sp.log(1 - ux) / r
    return {"t0_over_tau": t0, "n0_over_ninf": 1 - sp.exp(-t0), "tau_over_taux": r}
