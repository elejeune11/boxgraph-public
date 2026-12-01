def run(inputs, settings):
    rho = 1.0 / (inputs["spacing"] * 1e-9) ** 2  # 1/m^2
    ll = inputs["ll"] * 1e-6  # m
    kb = inputs["kb"] * 1e-3  # N/m
    return {"a1": rho * ll * kb / inputs["koff0"]}


def symbolic():
    import sympy as sp
    s, ll, kb, koff0 = sp.symbols("spacing ll kb koff0", positive=True)
    return {"a1": (1 / (s * sp.Float(1e-9)) ** 2) * ll * sp.Float(1e-6) * kb * sp.Float(1e-3) / koff0}
