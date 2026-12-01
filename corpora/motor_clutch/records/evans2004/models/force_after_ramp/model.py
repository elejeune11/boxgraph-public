def run(inputs, settings):
    # pN/s * ms -> pN needs 1e-3
    return {"f": inputs["rf"] * inputs["t"] * 1e-3}


def symbolic():
    import sympy as sp
    rf, t = sp.symbols("rf t", positive=True)
    return {"f": rf * t * sp.Rational(1, 1000)}
