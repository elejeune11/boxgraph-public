def run(inputs, settings):
    return {"k": 1.0 / (inputs["tau"] * 1e-3)}   # ms -> s


def symbolic():
    import sympy as sp
    tau = sp.Symbol("tau", positive=True)
    return {"k": 1 / (tau * sp.Rational(1, 1000))}
