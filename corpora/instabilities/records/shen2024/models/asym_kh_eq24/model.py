# Eq. 24 as printed: incompressible limit of the critical wavenumber.


def run(inputs, settings):
    rm = inputs["rm"]
    return {"kh": (3 * rm) ** (1 / 3) + 3 / 20 * rm}


def symbolic():
    import sympy as sp
    rm = sp.Symbol("rm", positive=True)
    return {"kh": (3 * rm) ** sp.Rational(1, 3) + sp.Rational(3, 20) * rm}
