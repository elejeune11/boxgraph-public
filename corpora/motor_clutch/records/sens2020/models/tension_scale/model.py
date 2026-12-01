def run(inputs, settings):
    # Pa*s * nm/s = 1e-9 N/m = 1e-3 uN/m
    return {"scale": inputs["a0"] * inputs["vbeta"] * 1e-3}


def symbolic():
    import sympy as sp
    a0, vb = sp.symbols("a0 vbeta", positive=True)
    return {"scale": a0 * vb * sp.Rational(1, 1000)}
