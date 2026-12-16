# Eq. 23 as printed: incompressible limit of the critical nominal strain.


def run(inputs, settings):
    rm = inputs["rm"]
    return {"eps": 0.25 * (3 * rm) ** (2 / 3) - 33 / 160 * rm * (3 * rm) ** (1 / 3) + (3 * rm) ** (5 / 3) / 24}


def symbolic():
    import sympy as sp
    rm = sp.Symbol("rm", positive=True)
    R = sp.Rational
    return {"eps": R(1, 4) * (3 * rm) ** R(2, 3) - R(33, 160) * rm * (3 * rm) ** R(1, 3) + R(1, 24) * (3 * rm) ** R(5, 3)}
