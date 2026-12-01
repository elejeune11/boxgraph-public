def run(inputs, settings):
    return {"fold": inputs["fi_3d"] / inputs["fi_1d"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("fi_3d fi_1d", positive=True)
    return {"fold": a / b}
