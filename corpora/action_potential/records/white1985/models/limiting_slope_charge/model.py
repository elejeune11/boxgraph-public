def run(inputs, settings):
    return {"q": 1.380649e-23 * inputs["T"] / 1.602176634e-19 * 1e3 / inputs["s"]}


def symbolic():
    import sympy as sp
    s, T = sp.symbols("s T", positive=True)
    return {"q": sp.Float(1.380649e-23 / 1.602176634e-19 * 1e3) * T / s}
