def run(inputs, settings):
    return {"lam_c": inputs["eta"] ** (-1.0 / 6.0) * inputs["V"] ** (-1.0 / 6.0)}


def symbolic():
    import sympy as sp
    eta, V = sp.symbols("eta V", positive=True)
    return {"lam_c": eta ** sp.Rational(-1, 6) * V ** sp.Rational(-1, 6)}
