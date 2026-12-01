def run(inputs, settings):
    return {"zetabar": inputs["zeta"] * inputs["L"] / inputs["a0"]}


def symbolic():
    import sympy as sp
    z, L, a0 = sp.symbols("zeta L a0", positive=True)
    return {"zetabar": z * L / a0}
