def run(inputs, settings):
    return {"a0": inputs["ll"] * 1e3 / inputs["h"] * inputs["eta"]}


def symbolic():
    import sympy as sp
    ll, h, eta = sp.symbols("ll h eta", positive=True)
    return {"a0": ll * 1000 / h * eta}
