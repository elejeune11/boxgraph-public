# C0 = zeta U^2 t. Ports: zeta in Pa s, U in mm/s, t in s; C0 in N.


def run(inputs, settings):
    U = inputs["U"] * 1e-3  # m/s
    return {"C0": inputs["zeta"] * U ** 2 * inputs["t"]}


def symbolic():
    import sympy as sp
    zeta, U, t = sp.symbols("zeta U t", positive=True)
    return {"C0": zeta * (U * sp.Rational(1, 1000)) ** 2 * t}
