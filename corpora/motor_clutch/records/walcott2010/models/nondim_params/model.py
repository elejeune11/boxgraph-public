# a = w kappa / kT [1/nm]; beta = kT/(2 kappa w^2); alpha = a L; beta/alpha.
# pN/nm * nm / (pN nm) = 1/nm; pN nm / (pN/nm * nm^2) = dimensionless.


def run(inputs, settings):
    kappa, w, kT, L = inputs["kappa"], inputs["w"], inputs["kT"], inputs["L"]
    a = w * kappa / kT
    beta = kT / (2.0 * kappa * w**2)
    return {"a": a, "beta": beta, "beta_over_alpha": beta / (a * L)}


def symbolic():
    import sympy as sp
    kappa, w, kT, L = sp.symbols("kappa w kT L", positive=True)
    a = w * kappa / kT
    beta = kT / (2 * kappa * w**2)
    return {"a": a, "beta": beta, "beta_over_alpha": beta / (a * L)}
