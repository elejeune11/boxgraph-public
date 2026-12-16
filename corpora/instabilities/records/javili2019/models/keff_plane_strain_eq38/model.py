# Eq. 38: vertical surface traction (Eq. 37) over vertical surface displacement (Eq. 29). C and cos(k xi) cancel.


def run(inputs, settings):
    mu, lam, k = inputs["mu_s"], inputs["lam_s"], inputs["k"]
    C = 1.0
    f_eta = C * (2 * mu + lam)
    v_eta = C * (3 * mu + lam) / (2 * mu * k)
    return {"K": f_eta / v_eta}


def symbolic():
    import sympy as sp
    mu, lam, k = sp.symbols("mu_s lam_s k", positive=True)
    return {"K": (2 * mu + lam) / ((3 * mu + lam) / (2 * mu * k))}
