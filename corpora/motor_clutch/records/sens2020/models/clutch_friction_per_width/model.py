# rho [1/m^2] * kb [N/m] / koff0 [1/s] = Pa*s/m; times 1e-9 m/nm -> Pa*s/nm


def run(inputs, settings):
    rho = 1.0 / (inputs["spacing"] * 1e-9) ** 2
    kb = inputs["kb"] * 1e-3  # pN/nm -> N/m
    return {"a1_per_ll": rho * kb / inputs["koff0"] * 1e-9}


def symbolic():
    import sympy as sp
    s, kb, koff0 = sp.symbols("spacing kb koff0", positive=True)
    return {"a1_per_ll": (1 / (s * sp.Float(1e-9)) ** 2) * kb * sp.Float(1e-3) / koff0 * sp.Float(1e-9)}
