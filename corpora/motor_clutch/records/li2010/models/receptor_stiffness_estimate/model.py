def run(inputs, settings):
    return {"kr": inputs["kl"] * inputs["L_l"] / inputs["L_r"]}


def symbolic():
    import sympy as sp
    kl, L_l, L_r = sp.symbols("kl L_l L_r", positive=True)
    return {"kr": kl * L_l / L_r}
