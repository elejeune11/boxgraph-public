def run(inputs, settings):
    return {"sigmabar": inputs["sigma"] / (inputs["scale"] * 1e-6)}


def symbolic():
    import sympy as sp
    s, sc = sp.symbols("sigma scale", positive=True)
    return {"sigmabar": s / (sc * sp.Float(1e-6))}
