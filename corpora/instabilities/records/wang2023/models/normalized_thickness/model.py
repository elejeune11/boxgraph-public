def run(inputs, settings):
    return {"h_bar": inputs["h"] * 1e-6 / inputs["x0"]}


def symbolic():
    import sympy as sp
    h, x0 = sp.symbols("h x0", positive=True)
    return {"h_bar": h * sp.Rational(1, 10 ** 6) / x0}
