# kl = E * L. Units: kPa * nm = 1e3 N/m^2 * 1e-9 m = 1e-6 N/m = 1e-3 pN/nm.


def run(inputs, settings):
    return {"kl": inputs["E"] * inputs["L"] * 1e-3}


def symbolic():
    import sympy as sp
    E, L = sp.symbols("E L", positive=True)
    return {"kl": E * L * sp.Rational(1, 1000)}
