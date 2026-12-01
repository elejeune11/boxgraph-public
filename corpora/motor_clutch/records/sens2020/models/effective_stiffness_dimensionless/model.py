def run(inputs, settings):
    return {"ksigmabar": inputs["ksigma"] / (inputs["a0"] * inputs["koff0"])}


def symbolic():
    import sympy as sp
    ks, a0, koff0 = sp.symbols("ksigma a0 koff0", positive=True)
    return {"ksigmabar": ks / (a0 * koff0)}
