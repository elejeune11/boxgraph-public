# Eq. 39, plane stress.


def run(inputs, settings):
    mu, lam, k = inputs["mu_s"], inputs["lam_s"], inputs["k"]
    return {"K": 8 * mu * (mu + lam) / (6 * mu + 5 * lam) * k}


def symbolic():
    import sympy as sp
    mu, lam, k = sp.symbols("mu_s lam_s k", positive=True)
    return {"K": 8 * mu * (mu + lam) / (6 * mu + 5 * lam) * k}
