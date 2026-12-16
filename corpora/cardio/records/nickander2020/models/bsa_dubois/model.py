"""Du Bois body surface area, BSA[m2] = 0.007184 W[kg]^0.425 H[cm]^0.725 (standard form; not printed in the paper)."""


def run(inputs, settings):
    return {"BSA": 0.007184 * inputs["W"] ** 0.425 * inputs["H"] ** 0.725}


def symbolic():
    import sympy as sp
    W, H = sp.symbols("W H", positive=True)
    return {"BSA": sp.Rational(7184, 1000000) * W ** sp.Rational(425, 1000) * H ** sp.Rational(725, 1000)}
