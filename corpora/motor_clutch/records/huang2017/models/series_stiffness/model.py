# Two springs in series (Table S4, "a series stiffness"): kappa = kc ks / (kc + ks).


def run(inputs, settings):
    kc, ks = inputs["kc"], inputs["ks"]
    return {"kappa": kc * ks / (kc + ks)}


def symbolic():
    import sympy as sp
    kc, ks = sp.symbols("kc ks", positive=True)
    return {"kappa": kc * ks / (kc + ks)}
