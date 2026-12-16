# Eq. 12: ratio of Allen's surface traction (Eq. 9 at eta = 0) to surface displacement (Eq. 11 at eta = 0).
# The amplitude A and sin(k xi) cancel; they are set to 1.


def run(inputs, settings):
    mu, lam, k = inputs["mu_s"], inputs["lam_s"], inputs["k"]
    A = 1.0
    sigma_etaeta_0 = -A * k**2
    u_eta_0 = -(3 * mu + lam) / (2 * mu * (2 * mu + lam)) * k * A
    return {"K": sigma_etaeta_0 / u_eta_0}


def symbolic():
    import sympy as sp
    mu, lam, k = sp.symbols("mu_s lam_s k", positive=True)
    return {"K": (-k**2) / (-(3 * mu + lam) / (2 * mu * (2 * mu + lam)) * k)}
