def run(inputs, settings):
    return {"dQ": 0.08 * inputs["Qi"]}


def symbolic():
    import sympy as sp
    Qi = sp.Symbol("Qi", positive=True)
    return {"dQ": sp.Rational(8, 100) * Qi}
