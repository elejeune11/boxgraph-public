def run(inputs, settings):
    h, nu, eta, V = (inputs[k] for k in ("h", "nu", "eta", "V"))
    B = h ** 3 / (12.0 * (1.0 - nu ** 2))
    return {"tc": (16.0 * eta * B / (3.0 * h ** 2 * V ** 2)) ** (1.0 / 3.0)}


def symbolic():
    import sympy as sp
    h, nu, eta, V = sp.symbols("h nu eta V", positive=True)
    B = h ** 3 / (12 * (1 - nu ** 2))
    return {"tc": (16 * eta * B / (3 * h ** 2 * V ** 2)) ** sp.Rational(1, 3)}
